using System.Text.Json;using System.Text.RegularExpressions;
namespace LabMind;
public record LocalizedSourceAnswer(string Answer,List<int> Citations,bool Translated,double TranslationMs,bool Complete);
public class SourceAnswerService(WorkerClient worker){
 static readonly Dictionary<string,string> ArabicTerms=new(StringComparer.OrdinalIgnoreCase){
 ["red blood cells"]="كريات الدم الحمراء",["white blood cells"]="كريات الدم البيضاء",["platelets"]="الصفائح الدموية",["hemoglobin"]="الهيموغلوبين",["hematocrit"]="الهيماتوكريت (نسبة حجم كريات الدم الحمراء إلى الدم)",["mean corpuscular volume (MCV)"]="متوسط حجم الكرية (MCV)",["glucose"]="الجلوكوز",["creatinine"]="الكرياتينين",["cholesterol"]="الكوليسترول",["triglycerides"]="الدهون الثلاثية",["sodium"]="الصوديوم",["potassium"]="البوتاسيوم",["calcium"]="الكالسيوم",["albumin"]="الألبومين",["bilirubin"]="البيليروبين"};
 public static string Focus(string text,string question,JsonElement anchors,int limit=720){
 var clean=text.Trim();var units=Regex.Split(clean,@"(?<=[.!?؟])\s+|\n+").Select(x=>x.Trim()).Where(x=>x.Length>12&&!Regex.IsMatch(x,@"^Other names[: ]|^\d+$",RegexOptions.IgnoreCase)).ToList();if(Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد",RegexOptions.IgnoreCase)){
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
 int maxUnits=Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد",RegexOptions.IgnoreCase)?2:Regex.IsMatch(question,@"what is|what are|ما هو|ما هي|شو يعني|شو هو",RegexOptions.IgnoreCase)?1:2;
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
 bool comparison=Regex.IsMatch(question,@"compare|difference|versus|\bvs\b|الفرق|قارن",RegexOptions.IgnoreCase);int count=comparison?Math.Min(2,chunks.Count):1;var blocks=new List<string>();var citations=new List<int>();bool translated=false,complete=true;double elapsed=0;
 for(int i=0;i<count;i++){
 var c=chunks[i];var names=MeasurementNames(c.Text);
 if(names.Count>0&&!comparison&&!Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد|why|risk|prepare|ليش|مخاطر|تحضير",RegexOptions.IgnoreCase)){
 var rendered=new List<string>();foreach(var name in names){if(ar&&ArabicTerms.TryGetValue(name,out var arabic)){rendered.Add(arabic);continue;}var term=await Localize(name,c);rendered.Add(term);}
 blocks.Add((ar?"يقيس هذا الفحص المؤشرات الآتية":"This test measures the following indicators")+$" [{i+1}]:\n\n"+string.Join("\n",rendered.Select(x=>"- "+x)));citations.Add(i+1);continue;
 }
 var span=Focus(c.Text,question,anchors);var value=await Localize(span,c);blocks.Add(value+$" [{i+1}]");citations.Add(i+1);
 }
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
