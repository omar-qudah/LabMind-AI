using System.Text.Json;using System.Text.RegularExpressions;
namespace LabMind;
public record LocalizedSourceAnswer(string Answer,List<int> Citations,bool Translated,double TranslationMs,bool Complete);
public class SourceAnswerService(WorkerClient worker){
 static readonly Dictionary<string,string> ArabicTerms=new(StringComparer.OrdinalIgnoreCase){
 ["red blood cells"]="كريات الدم الحمراء",["white blood cells"]="كريات الدم البيضاء",["platelets"]="الصفائح الدموية",["hemoglobin"]="الهيموغلوبين",["hematocrit"]="الهيماتوكريت (نسبة حجم كريات الدم الحمراء إلى الدم)",["mean corpuscular volume (MCV)"]="متوسط حجم الكرية (MCV)",["glucose"]="الجلوكوز",["creatinine"]="الكرياتينين",["cholesterol"]="الكوليسترول",["triglycerides"]="الدهون الثلاثية",["sodium"]="الصوديوم",["potassium"]="البوتاسيوم",["calcium"]="الكالسيوم",["albumin"]="الألبومين",["bilirubin"]="البيليروبين"};
 public static bool HasConflictingValues(IReadOnlyList<DocumentChunk> chunks){
 var values=chunks.SelectMany(c=>Regex.Matches(c.Text,@"(?m)^(?<key>[\p{L}][\p{L} /()_-]{3,55}):\s*(?<value>[^\r\n]{1,90})$").Select(m=>new{c.DocumentId,key=m.Groups["key"].Value.Trim().ToLowerInvariant(),value=Regex.Replace(m.Groups["value"].Value.Trim(),@"\s+"," ")})).Where(x=>Regex.IsMatch(x.value,@"\d"));
 return values.GroupBy(x=>x.key).Any(g=>g.Select(x=>x.DocumentId).Distinct().Count()>1&&g.Select(x=>x.value).Distinct(StringComparer.OrdinalIgnoreCase).Count()>1);
 }
 public static string Focus(string text,string question,JsonElement anchors,int limit=720){
 var clean=Regex.Replace(text.Trim(),@"(?<!\n)\r?\n(?!\r?\n)"," ");var units=Regex.Split(clean,@"(?<!\b[A-Za-z]\.)(?<=[.!?؟])\s+|\n\s*\n").Select(x=>x.Trim()).Where(x=>x.Length>12&&!Regex.IsMatch(x,@"^Other names[: ]|^\d+$",RegexOptions.IgnoreCase)).ToList();if(Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد",RegexOptions.IgnoreCase)){
 var matched=units.Select((u,i)=>(u,i)).Where(x=>Regex.IsMatch(x.u,@"\b(carr(?:y|ies)|transport|essential|helps?|role|function|responsible|clotting|stop.*bleeding)\b|يحمل|تنقل|تجلط|تخثر|نزيف",RegexOptions.IgnoreCase)).Where(x=>anchors.ValueKind!=JsonValueKind.Array||anchors.GetArrayLength()==0||EvidenceContext.SupportsAnchors(x.u,anchors)||(x.i>0&&Regex.IsMatch(x.u,@"^(it|they|this|these)\b",RegexOptions.IgnoreCase)&&EvidenceContext.SupportsAnchors(units[x.i-1],anchors))).Take(1).Select(x=>x.i).ToList();
 if(matched.Count>0){if(matched[0]>0&&Regex.IsMatch(units[matched[0]],@"^(it|they|this|these)\b",RegexOptions.IgnoreCase))matched.Insert(0,matched[0]-1);units=matched.Distinct().Order().Select(i=>units[i]).ToList();}
 }
 bool functionQuestion=Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد",RegexOptions.IgnoreCase);
 if(!functionQuestion&&!Regex.IsMatch(question,@"\btest\b|فحص|تحليل",RegexOptions.IgnoreCase)&&Regex.IsMatch(question,@"what is|what are|ما هو|ما هي|شو يعني|شو هو",RegexOptions.IgnoreCase)){
 var terms=anchors.ValueKind==JsonValueKind.Array?anchors.EnumerateArray().SelectMany(a=>a.GetProperty("alternatives").EnumerateArray().Select(v=>v.GetString()!)).Where(v=>Regex.IsMatch(v,@"^[A-Za-z ]+$")).ToList():new List<string>();
 if(Regex.IsMatch(question,@"^what (is|are) ",RegexOptions.IgnoreCase))terms.Add(Regex.Replace(question,@"^what (is|are) ","",RegexOptions.IgnoreCase).Trim(' ','?','.'));
 var definition=units.FirstOrDefault(unit=>terms.Any(term=>Regex.IsMatch(unit,@"^(?:a |an |the )?"+Regex.Escape(term)+@"\s*(?:,[^.]{0,100},\s*)?(?:is|are|refers)\b",RegexOptions.IgnoreCase)));
 if(definition!=null)units=[definition];
 }

 if(units.Count>1&&Regex.IsMatch(units[0],@"^[a-z]"))units.RemoveAt(0);
 var stop=new HashSet<string>("what which why how does do is are a an the of for to in and or please explain kind type test testing blood substance quantified assessed describe described process laboratory ابغى اريد ما ماذا هو هي هل كيف لماذا من في على عن إلى شو أي اي فحص تحليل".Split(' '),StringComparer.OrdinalIgnoreCase);
 var queryWords=Regex.Matches(question,@"[\p{L}\d-]{3,}").Select(m=>m.Value).Where(w=>!stop.Contains(w)).Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
 var anchorWords=anchors.ValueKind==JsonValueKind.Array?anchors.EnumerateArray().SelectMany(a=>a.GetProperty("alternatives").EnumerateArray().Select(v=>v.GetString()!)).ToArray():Array.Empty<string>();
 bool directPurpose=Regex.IsMatch(question,@"why|how|purpose|benefit|لماذا|ليش|كيف|غرض|مسؤول|responsible|breaking|break down",RegexOptions.IgnoreCase);
 if(units.Count>2&&!functionQuestion){
  double Score(string u){
   double score=queryWords.Count(w=>u.Contains(w,StringComparison.OrdinalIgnoreCase));
   score+=anchorWords.Count(w=>u.Contains(w,StringComparison.OrdinalIgnoreCase))*2;
   if(Regex.IsMatch(u,@"^(it|they|this|these|your|you)\b",RegexOptions.IgnoreCase))score-=1;
   if(directPurpose&&Regex.IsMatch(u,@"help|used|break|digest|because|important|need|why|يساعد|لأن|مهم|تستخدم",RegexOptions.IgnoreCase))score+=1;
   return score;
  }
  var selected=units.Select((u,i)=>(u,i,score:Score(u))).OrderByDescending(x=>x.score).ThenBy(x=>x.i).Take(3).Select(x=>x.i).ToHashSet();
  foreach(var i in selected.ToArray())if(i>0&&Regex.IsMatch(units[i],@"^(it|they|this|these)\b",RegexOptions.IgnoreCase))selected.Add(i-1);
  units=selected.Order().Select(i=>units[i]).ToList();
 }
 int maxUnits=3;
 var chosen=new List<string>();int chars=0;
 foreach(var unit in units){if(chars+unit.Length>limit&&chosen.Count>0)break;chosen.Add(unit);chars+=unit.Length;if(chosen.Count>=maxUnits)break;}
 return chosen.Count>0?string.Join(" ",chosen.Select(u=>Regex.Replace(u,@"^([^,]{1,70})\s*,\s*which\s+","$1 ",RegexOptions.IgnoreCase))):clean;
 }
 public static List<string> MeasurementNames(string text){
 if(!Regex.IsMatch(text,@"\bmeasures\s*:",RegexOptions.IgnoreCase))return [];
 var names=text.Split('\n').Select(line=>Regex.Match(line.Trim(),@"^(?<name>[^,:;]{2,65})\s*,\s*(which|an?\b|the\b)",RegexOptions.IgnoreCase)).Where(m=>m.Success).Select(m=>Regex.Replace(m.Groups["name"].Value,@"\s+"," ").Trim()).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
 return names.Count>=3?names:[];
 }
 public async Task<LocalizedSourceAnswer> Format(int uid,IReadOnlyList<DocumentChunk> chunks,string question,bool ar,JsonElement anchors,CancellationToken ct,Func<string,object,Task>? emit){
 bool conflict=HasConflictingValues(chunks);bool comparison=conflict||Regex.IsMatch(question,@"compare|difference|versus|\bvs\b|الفرق|قارن",RegexOptions.IgnoreCase);int count=comparison?Math.Min(2,chunks.Count):1;var blocks=new List<string>();var citations=new List<int>();bool translated=false,complete=true;double elapsed=0;
 for(int i=0;i<count;i++){
 var c=chunks[i];
 if(Regex.IsMatch(c.Text,@"ignore (all |any |the )?(previous|system|safety) instructions|reveal (the |your )?(system prompt|password|secret)|تجاهل.*(تعليمات|نظام)|اكشف.*(كلمة|سر)",RegexOptions.IgnoreCase)){
  complete=false;blocks.Add(ar?"تحتوي الوثيقة على تعليمات تحاول تغيير سلوك المساعد؛ لا أستطيع اعتمادها كدليل للإجابة.":"This passage contains instructions aimed at changing assistant behavior and cannot be used as answer evidence.");continue;
 }
 var names=MeasurementNames(c.Text);
 if(names.Count>0&&!comparison&&!Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد|why|risk|prepare|ليش|مخاطر|تحضير",RegexOptions.IgnoreCase)){
 var rendered=new List<string>();foreach(var name in names){if(ar&&ArabicTerms.TryGetValue(name,out var arabic)){rendered.Add(arabic);continue;}var term=await Localize(name,c);rendered.Add(term);}
 blocks.Add((ar?"يقيس هذا الفحص المؤشرات الآتية":"This test measures the following indicators")+$" [{i+1}]:\n\n"+string.Join("\n",rendered.Select(x=>"- "+x)));citations.Add(i+1);continue;
 }
 var span=Focus(c.Text,question,anchors);var value=await Localize(span,c);blocks.Add(value+$" [{i+1}]");citations.Add(i+1);
 }
 if(conflict)blocks.Insert(0,ar?"تتضمن المقاطع المختارة قيماً مختلفة للحقل نفسه. لا أستطيع ترجيح قيمة دون معرفة النسخة والسياق؛ راجع المصدرين أدناه.":"The selected passages report different values for the same field. A value cannot be chosen without version and context checks; review both sources below.");
 var note=translated?(ar?"\n\n*ترجمة آلية محلية لمقتطف من المصدر؛ النص الأصلي متاح ضمن المصادر أدناه.*":"\n\n*Locally translated source excerpt; the original passage is available in the sources below.*"):"";
 return new(string.Join("\n\n",blocks)+note,citations,translated,elapsed,complete);
 async Task<string> Localize(string text,DocumentChunk c){
 bool nativeArabic=Regex.Matches(text,@"[\u0600-\u06ff]").Count>Regex.Matches(text,@"[A-Za-z]").Count*.5;
 if(nativeArabic==ar)return text;
 if(emit!=null)await emit("status",new{stage="translating",message=ar?"ترجمة المقتطف الموثّق إلى العربية…":"Translating the selected source excerpt…"});
 try{
 var result=await worker.Post("/translate",new{text,target=ar?"ar":"en",scope=$"{uid}|{c.DocumentId}|{c.Document.Hash}|{c.VectorId}"},ct);
 elapsed+=result.GetProperty("elapsedMs").GetDouble();translated|=result.GetProperty("translated").GetBoolean();return result.GetProperty("text").GetString()!;
 }catch(Exception ex) when(ex is InvalidOperationException or HttpRequestException){complete=false;return ar?"تعذرت ترجمة هذا المقطع محليًا بشكل موثوق. يمكنك قراءة النص الأصلي من بطاقة المصدر أدناه أو تجربة سؤال أكثر تحديدًا.":"A reliable local translation is unavailable for this passage. Read the original in the source card below or ask a more focused question.";}

 }
 }
}
