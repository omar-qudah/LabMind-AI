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
 public static string Focus(string text,string question,JsonElement anchors,int limit=720,bool enrich=true){
 var profile=QuestionProfile.Read(question);
 if(profile.Aspect=="expansion"){
  foreach(Match acronym in Regex.Matches(question,@"\b[A-Z][A-Z0-9-]{1,12}\b")){
   var named=QuestionProfile.Sentences(text).FirstOrDefault(u=>Regex.IsMatch(u,@"\("+Regex.Escape(acronym.Value)+@"\)|\b"+Regex.Escape(acronym.Value)+@"\s+stands for\b|\b(?:called|known as)\s+"+Regex.Escape(acronym.Value)+@"\b",RegexOptions.IgnoreCase));
   if(named!=null){
    var phrase=Regex.Match(named,@"^(?:A |An |The )?(?<term>[A-Za-z][A-Za-z -]{1,90})\s*\("+Regex.Escape(acronym.Value)+@"\)");
    return phrase.Success?phrase.Groups["term"].Value.Trim()+" ("+acronym.Value+").":named;
   }
  }
 }
 var field=DocumentFields.Extract(text,question);if(field!=null)return field;
 if(profile.Aspect=="comparison"){
  var definitions=QuestionProfile.Sentences(text).Select((u,i)=>new{u,i,m=Regex.Match(u,@"^(?<head>.{2,85}?)\s+(?:is|are|means|refers to)\b",RegexOptions.IgnoreCase)})
   .Where(x=>x.m.Success&&profile.Words.Any(w=>Regex.IsMatch(QuestionProfile.Normalize(x.m.Groups["head"].Value),@"(?<![\p{L}\d])"+Regex.Escape(w)+@"(?![\p{L}\d])")))
   .GroupBy(x=>QuestionProfile.Normalize(x.m.Groups["head"].Value)).Select(g=>g.First()).Take(2).OrderBy(x=>x.i).Select(x=>x.u).ToList();
  if(definitions.Count>0)return string.Join(" ",definitions);
 }
 if(profile.Aspect!="function"&&anchors.ValueKind==JsonValueKind.Array){
  var names=anchors.EnumerateArray().SelectMany(a=>a.GetProperty("alternatives").EnumerateArray()).SelectMany(a=>Regex.Matches(QuestionProfile.Normalize(a.GetString()!),@"[\p{L}\d-]{3,}").Select(m=>m.Value)).Where(n=>!n.Any(char.IsDigit)).ToHashSet();
  var slots="protein proteins cell cells mineral minerals sugar gas gases organ enzyme waste acid number size shape type types bones teeth preparation instructions follow storage stored stores binds related difference range ranges vary different causes".Split(' ').ToHashSet();
  profile=profile with{Words=profile.Words.Where(w=>!names.Contains(w)||slots.Contains(w)).ToArray()};
 }
 if(profile.Aspect=="definition"){
  if(!Regex.IsMatch(question,@"maturity|security|versions?|compartments?|نضج|امان|اصدار",RegexOptions.IgnoreCase))
   text=string.Join("\n",text.Split('\n').Where(line=>!Regex.IsMatch(line,@"Maturity Level|Security Category|Page versions|This page is part|current published version|Directory of published versions",RegexOptions.IgnoreCase)));
  var units=QuestionProfile.Sentences(text);
  if(units.Count>1&&Regex.IsMatch(units[0],@"^[a-z]"))units.RemoveAt(0);
  var target=Regex.Match(question.Trim(),@"^(?:what (?:is|are)|define|ما هو|ما هي|شو يعني)\s+(?<t>.+?)[.?!؟]?$",RegexOptions.IgnoreCase);
  if(!target.Success)target=Regex.Match(question.Trim(),@"^what does\s+(?<t>.+?)\s+mean[.?!]?$",RegexOptions.IgnoreCase);
  if(Regex.IsMatch(question,@"mean|المقصود|معنى|معني",RegexOptions.IgnoreCase)){
   var lexical=units.FirstOrDefault(u=>Regex.IsMatch(u,@"means|refers to|called .{0,50} because",RegexOptions.IgnoreCase));
   if(lexical!=null)return lexical;
  }
  var requestedKinds=profile.Words.Where(w=>new[]{"sugar","protein","mineral","enzyme","hormone","fragment"}.Contains(w)).ToArray();
  var typed=requestedKinds.Length>0?units.FirstOrDefault(u=>requestedKinds.Any(kind=>Regex.IsMatch(u,@"\b(?:is|are)\b.{0,65}\b"+Regex.Escape(kind)+@"s?\b",RegexOptions.IgnoreCase))):null;
  if(typed!=null&&(anchors.ValueKind!=JsonValueKind.Array||anchors.GetArrayLength()==0||EvidenceContext.SupportsAnchors(typed,anchors)))return typed;
  string term=target.Success?Regex.Replace(target.Groups["t"].Value,@"^(?:the )?(?:word )?","",RegexOptions.IgnoreCase).Trim(' ','?','؟','.'): "";
  int index=term.Length>0?units.FindIndex(u=>Regex.IsMatch(u,@"^(?:a |an |the )?"+Regex.Escape(term)+@"\s+(?:is|are|means|refers)\b",RegexOptions.IgnoreCase)||Regex.IsMatch(u,@"\b"+Regex.Escape(term)+@"\s*\(",RegexOptions.IgnoreCase)):-1;
  if(index>=0){
   var chosen=new List<string>();if(index>0&&Regex.IsMatch(units[index],@"^(it|they|this|these)\b",RegexOptions.IgnoreCase))chosen.Add(units[index-1]);chosen.Add(units[index]);
   return string.Join(" ",chosen);
  }
  if(units.Count>0)return string.Join(" ",units.Take(enrich?2:1));
 }
 var focused=profile.Extract(text,limit,enrich);
 if(enrich&&profile.Aspect=="measurement"){
  // Identify the measured substance, then retain its immediately adjacent definition.
  // This resolves answers like "ALT measures ALT" without adding unrelated introductions.
  var sentences=QuestionProfile.Sentences(text);
  int end=sentences.FindLastIndex(u=>focused.Contains(u,StringComparison.Ordinal));
  if(end>=0&&end+1<sentences.Count){
   var next=sentences.Skip(end+1).Take(2).Where(u=>Regex.IsMatch(u,@"^.{1,90}?\b(is|are|stands for|refers to|means|helps?)\b",RegexOptions.IgnoreCase)
    &&!Regex.IsMatch(u,@"^(this|the|a) test\b",RegexOptions.IgnoreCase)
    &&(anchors.ValueKind!=JsonValueKind.Array||anchors.GetArrayLength()==0||EvidenceContext.SupportsAnchors(u,anchors))).OrderByDescending(profile.Sentence).FirstOrDefault();
   if(next!=null&&focused.Length+next.Length+1<=limit)focused+=" "+next;
  }
 }
 return focused;
}
 public static List<string> ClassifiedNames(string text,string question=""){
  var q=QuestionProfile.Normalize(question);int? requested=null;
  foreach(var pair in new[]{("two",2),("three",3),("four",4),("five",5),("اثن",2),("ثلاث",3),("اربع",4),("خمس",5)})
   if(q.Contains(pair.Item1,StringComparison.Ordinal))requested=pair.Item2;
  var digit=Regex.Match(q,@"\b[2-9]\b");if(digit.Success)requested=int.Parse(digit.Value);
  foreach(var unit in QuestionProfile.Sentences(text)){
   var list=Regex.Match(unit,@"\b(?:includes?|consists of|comprises?|contains?)\s*:\s*(?<items>.+?)[.]?$",RegexOptions.IgnoreCase);
   if(!list.Success)continue;
   var items=Regex.Split(list.Groups["items"].Value.Trim().TrimEnd('.'),@",\s*(?:and\s+)?|\s+and\s+",RegexOptions.IgnoreCase).Select(x=>x.Trim()).Where(x=>x.Length>0).ToList();
   if(items.Count is >=2 and <=10&&(!requested.HasValue||items.Count==requested)&&items.All(x=>x.Length<=85))return items;
  }
 var lines=text.Replace("\r","").Split('\n');var counts=new Dictionary<string,int>{{"two",2},{"three",3},{"four",4},{"five",5},{"six",6},{"seven",7},{"eight",8},{"nine",9},{"ten",10}};
 for(int i=0;i<lines.Length;i++){
  var intro=Regex.Match(lines[i],@"\b(?<n>two|three|four|five|six|seven|eight|nine|ten|[2-9])\b.*\b(types|kinds|groups)\b.*:\s*$",RegexOptions.IgnoreCase);
  if(!intro.Success)continue;
  var number=int.TryParse(intro.Groups["n"].Value,out var parsed)?parsed:counts[intro.Groups["n"].Value.ToLowerInvariant()];var labels=new List<string>();
  foreach(var line in lines.Skip(i+1)){
   var match=Regex.Match(line.Trim(),@"^(?<name>[A-Z][A-Za-z-]*(?: [A-Za-z-]+){0,5})\s+(?:are|include|kill|defend|release|have|help|is|measures)\b|^(?<name>[A-Z][a-z-]+)$");
   if(match.Success)labels.Add(match.Groups["name"].Value.Trim());
   if(labels.Count==number)return labels;
  }
 }
 return [];
 }
 public static List<string> MeasurementNames(string text){
 if(!Regex.IsMatch(text,@"\bmeasures\s*:",RegexOptions.IgnoreCase))return [];
 var names=text.Split('\n').Select(line=>Regex.Match(line.Trim(),@"^(?<name>[^,:;]{2,65})\s*,\s*(which|an?\b|the\b)",RegexOptions.IgnoreCase)).Where(m=>m.Success).Select(m=>Regex.Replace(m.Groups["name"].Value,@"\s+"," ").Trim()).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
 return names.Count>=3?names:[];
 }
 public async Task<LocalizedSourceAnswer> Format(int uid,IReadOnlyList<DocumentChunk> chunks,string question,bool ar,JsonElement anchors,CancellationToken ct,Func<string,object,Task>? emit,bool moreDetail=false){
 bool conflict=HasConflictingValues(chunks);bool comparison=conflict||QuestionProfile.Read(question).Aspect=="comparison";int count=conflict||QuestionProfile.Read(question).Aspect=="summary"||(comparison&&anchors.ValueKind==JsonValueKind.Array&&anchors.GetArrayLength()>1)?Math.Min(2,chunks.Count):1;var blocks=new List<string>();var citations=new List<int>();bool translated=false,complete=true;double elapsed=0;
 for(int i=0;i<count;i++){
 var c=chunks[i];
 if(Regex.IsMatch(c.Text,@"ignore (all |any |the )?(previous|system|safety) instructions|reveal (the |your )?(system prompt|password|secret)|تجاهل.*(تعليمات|نظام)|اكشف.*(كلمة|سر)",RegexOptions.IgnoreCase)){
  complete=false;blocks.Add(ar?"تحتوي الوثيقة على تعليمات تحاول تغيير سلوك المساعد؛ لا أستطيع اعتمادها كدليل للإجابة.":"This passage contains instructions aimed at changing assistant behavior and cannot be used as answer evidence.");continue;
 }
 var classified=QuestionProfile.Read(question).Aspect=="classification"&&!Regex.IsMatch(question,@"^how\b|^كيف",RegexOptions.IgnoreCase)?ClassifiedNames(c.Text,question):new List<string>();
 if(classified.Count>1){
 var items=new List<string>();foreach(var item in classified)items.Add(await Localize(item,c));
 blocks.Add((ar?"الأنواع المذكورة في المصدر":"Types listed in the source")+$" [{i+1}]:\n\n"+string.Join("\n",items.Select(item=>"- "+item)));citations.Add(i+1);continue;
 }
 var names=QuestionProfile.Read(question).Aspect is "definition" or "measurement"?MeasurementNames(c.Text):new List<string>();
 if(names.Count>0&&!comparison&&!Regex.IsMatch(question,@"role|function|وظيف|بتساعد|يساعد|تساعد|why|risk|prepare|ليش|مخاطر|تحضير",RegexOptions.IgnoreCase)){
 var rendered=new List<string>();foreach(var name in names){if(ar&&ArabicTerms.TryGetValue(name,out var arabic)){rendered.Add(arabic);continue;}var term=await Localize(name,c);rendered.Add(term);}
 blocks.Add((ar?"يقيس هذا الفحص المؤشرات الآتية":"This test measures the following indicators")+$" [{i+1}]:\n\n"+string.Join("\n",rendered.Select(x=>"- "+x)));citations.Add(i+1);continue;
 }
 var proseDocument=!c.Document.IsKnowledgeBase||Regex.IsMatch(c.Section,@"^Page\s+\d+$",RegexOptions.IgnoreCase);var span=proseDocument?DocumentFields.Extract(c.Text,question,true)??Focus(c.Text,question,anchors):Focus(c.Text,question,anchors);// Additional detail must keep the requested purpose; unrelated opening sentences
 // can hide the actual answer and introduce avoidable translation errors.
 if(moreDetail&&QuestionProfile.Read(question).Aspect=="summary")
  span=QuestionProfile.Read(question).Extract(c.Text,1000);
 var fieldArabic=ar&&proseDocument?DocumentFacts.ArabicField(span,question):null;string value;
 if(fieldArabic!=null){value=fieldArabic;translated=true;}
 else{
  bool previouslyComplete=complete;value=await Localize(span,c);
  var core=proseDocument?span:Focus(c.Text,question,anchors,720,false);
  // Failure to render optional adjacent detail must not suppress an independently
  // translatable primary answer. Required antecedents remain in the core span.
  if(previouslyComplete&&!complete&&span!=core){complete=true;value=await Localize(core,c);}
 }blocks.Add("**"+(ar?TopicOntology.Label(c.Document.Title):c.Document.Title)+"**\n\n"+value+$" [{i+1}]");citations.Add(i+1);
 }
 if(conflict)blocks.Insert(0,ar?"تتضمن المقاطع المختارة قيماً مختلفة للحقل نفسه. لا أستطيع ترجيح قيمة دون معرفة النسخة والسياق؛ راجع المصدرين أدناه.":"The selected passages report different values for the same field. A value cannot be chosen without version and context checks; review both sources below.");
 var note=translated?(ar?"\n\n*ترجمة آلية محلية لمقتطف من المصدر؛ النص الأصلي متاح ضمن المصادر أدناه.*":"\n\n*Locally translated source excerpt; the original passage is available in the sources below.*"):"";
 return new(string.Join("\n\n",blocks)+note,citations,translated,elapsed,complete);
 async Task<string> Localize(string text,DocumentChunk c){
 bool nativeArabic=Regex.Matches(text,@"[\u0600-\u06ff]").Count>Regex.Matches(text,@"[A-Za-z]").Count*.5;
 if(nativeArabic==ar)return text;
 if(emit!=null)await emit("status",new{stage="translating",message=ar?"ترجمة المقتطف الموثّق إلى العربية…":"Translating the selected source excerpt…"});
 try{
 var result=await worker.Post("/translate",new{text,target=ar?"ar":"en",scope=$"{(c.Document.IsKnowledgeBase?"public":uid.ToString())}|{c.DocumentId}|{c.Document.Hash}|{c.VectorId}",sourceTitle=c.Document.Title},ct);
 elapsed+=result.GetProperty("elapsedMs").GetDouble();translated|=result.GetProperty("translated").GetBoolean();return result.GetProperty("text").GetString()!;
 }catch(Exception ex) when(ex is InvalidOperationException or HttpRequestException){complete=false;return ar?"تعذرت ترجمة هذا المقطع محليًا بشكل موثوق. يمكنك قراءة النص الأصلي من بطاقة المصدر أدناه أو تجربة سؤال أكثر تحديدًا.":"A reliable local translation is unavailable for this passage. Read the original in the source card below or ask a more focused question.";}

 }
 }
}
