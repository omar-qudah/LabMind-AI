using System.Text.RegularExpressions;
namespace LabMind;
public record DocumentFact(string Text,double Score);
/// <summary>Extract an actual source sentence from user documents; no answer values are seeded.</summary>
public static class DocumentFacts{
 static readonly HashSet<string> Stop=("this that these those its their it what which how when where who is are was were the a an of in on at for to from with by as and or does do did " +
 "function role describe work works time period called named standard many much number total current exact tell please give show explain name used use uses using uploaded attached according document file handbook laboratory lab department internal simulated simulation fictional demonstration demo " +
 "مرفوع مرفقة مرفق ملف وثيقة هاظ هاي هذا هذه ما ماذا هو هي هل كيف متي متى وين اين شو اي من في علي على عن الي الى بدي اريد حسب الملف الوثيقة اسم مختبر المختبر قسم القسم يستخدم المستخدمة المستخدم مستخدم مستخدمة كم قديش بيعمل وظيفة دور").Split(' ').ToHashSet();
 static readonly Dictionary<string,string> Synonyms=new(){
 ["يغلق"]="close",["اغلاق"]="close",["يفتح"]="open",["خارجي"]="external",["مكتب"]="desk",["messaging"]="message",["messages"]="message",["قوارير"]="vial",["قارورة"]="vial",["تعليمية"]="training",["تدريب"]="training",["عدد"]="count",["كمية"]="count",["مجهر"]="microscope",["هيموغلوبين"]="hemoglobin",["ارشيف"]="archive",["استمارات"]="form",["استمارة"]="form",["facility"]="facility",["institution"]="facility",["site"]="facility",["منشاة"]="facility",["منشأه"]="facility",
 ["code"]="code",["identifier"]="code",["رمز"]="code",["كود"]="code",["معرف"]="code",
 ["analyzer"]="analyzer",["analyser"]="analyzer",["جهاز"]="analyzer",["محلل"]="analyzer",
 ["hematology"]="hematology",["haematology"]="hematology",["دم"]="hematology",
 ["chemistry"]="chemistry",["كيمياء"]="chemistry",["chem"]="chemistry",
 ["microbiology"]="microbiology",["احياء"]="microbiology",
 ["meeting"]="meeting",["اجتماع"]="meeting",["quality"]="quality",["جودة"]="quality",["review"]="review",["مراجعة"]="review",
 ["weekly"]="weekly",["اسبوعي"]="weekly",["اسبوعية"]="weekly",
 ["middleware"]="middleware",["وسيط"]="middleware",["وسيطة"]="middleware",["المشروع"]="project",["مشروع"]="project",["نسخ"]="backup",["نسخة"]="backup",["مستهدفة"]="target",["مستهدف"]="target",["للدم"]="hematology",["لكيمياء"]="chemistry",["service"]="service",["خدمة"]="service",
 ["target"]="target",["هدف"]="target",["مستهدف"]="target",["turnaround"]="turnaround",["انجاز"]="turnaround",["مدة"]="duration",
 ["minutes"]="minute",["دقيقة"]="minute",["دقائق"]="minute",["hours"]="hour",["ساعة"]="hour",["ساعات"]="hour",
 ["coordinator"]="coordinator",["منسق"]="coordinator",["مسؤول"]="coordinator",
 ["backup"]="backup",["backups"]="backup",["احتياطي"]="backup",["احتياطية"]="backup",
 ["retained"]="retention",["retention"]="retention",["احتفاظ"]="retention",["حفظ"]="retention",
 ["schedule"]="schedule",["موعد"]="schedule",["date"]="schedule",["تاريخ"]="schedule",
 ["samples"]="sample",["records"]="record",["عينات"]="sample",["عينة"]="sample",["سجل"]="record",["سجلات"]="record",
 ["roles"]="role",["صلاحيات"]="role",["ادوار"]="role",["دور"]="role",["ساعات"]="hour",
 ["checklist"]="checklist",["قائمة"]="checklist",["form"]="form",["نموذج"]="form",
 ["operates"]="operating",["operated"]="operating",["operating"]="operating",["دوام"]="operating",["عمل"]="operating",["support"]="support",["دعم"]="support"
 };
 public static string[] Words(string text){
  var s=QuestionProfile.Normalize(text);
  return Regex.Matches(s,@"[\p{L}\d]+(?:[-_][\p{L}\d]+)*").Select(m=>m.Value)
   .Select(w=>Regex.IsMatch(w,@"^[\u0621-\u064a]+$")?Regex.Replace(w,@"^(?:بال|لل|وال|ال)",""):w)
   .Where(w=>w.Length>1&&!Stop.Contains(w))
   .Select(w=>Synonyms.GetValueOrDefault(w,w.Length>4&&w.EndsWith('s')?w[..^1]:w))
   .Distinct().ToArray();
 }
 static readonly HashSet<string> Generic=new[]{"training","count","turnaround","code","analyzer","service","target","duration","minute","hour","schedule","weekly","sample","record","form"}.ToHashSet();
 public static List<string> Sentences(string text){
  // Preserve PDF paragraph breaks, but join wrapped lines before sentence splitting.
  text=Regex.Replace(text.Replace("\r",""),@"(?<!\n)\n(?!\n)"," ");
  var parts=Regex.Split(text,@"\n\s*\n|(?<=[.!?؟])\s+(?=[\p{Lu}\u0621-\u064a])");
  return parts.Select(s=>Regex.Replace(s,@"\s+"," ").Trim()).Where(s=>s.Length>=10&&!Regex.IsMatch(s,@"^(?:\d+\s+)?(?:what|how|why|when|where|who|which|is there|are there)\b[^?]*\?$",RegexOptions.IgnoreCase)&&!Regex.IsMatch(s,@"^[A-Z][A-Z /_-]+$")&&!Regex.IsMatch(s,@"^\d{1,2}\s+\p{Lu}[^.!?:]*$")).ToList();
 }
 public static DocumentFact? Find(string text,string question){
  if(QuestionProfile.Read(question).Aspect is "summary" or "comparison")return null;
  var query=Words(question);if(query.Length==0)return null;
  var specific=query.Where(w=>!Generic.Contains(w)).ToArray();
  var candidates=new List<DocumentFact>();
  foreach(var sentence in Sentences(text)){
   var terms=Words(sentence).ToHashSet();
   var matched=query.Where(terms.Contains).ToArray();
   // A named subject/department is essential; a coincidental number or "code" is insufficient.
   var subjectMatches=specific.Count(terms.Contains);
   if(specific.Length>0&&(subjectMatches==0||(double)subjectMatches/specific.Length<.6))continue;
   if(specific.Any(w=>Regex.IsMatch(w,@"\d")&&!terms.Contains(w)))continue;
   if(matched.Length==0)continue;
   var lexical=(double)matched.Length/query.Length;
   if(lexical<.34)continue;
   var aspect=QuestionProfile.Read(question).Aspect;
   if(aspect=="location"&&!Regex.IsMatch(sentence,@"\b(located|location|stored|kept|room|shelf|found|in)\b|موقع|غرفة|مكان",RegexOptions.IgnoreCase))continue;
   bool identifier=aspect=="identifier";
   bool timing=QuestionProfile.Read(question).Aspect is "date" or "interval"||query.Contains("turnaround")||query.Contains("duration");
   if(identifier&&!Regex.IsMatch(sentence,@"\b(code|identifier|asset|form|checklist)\b|رمز|كود|معرف|نموذج",RegexOptions.IgnoreCase))continue;
   if(timing&&!Regex.IsMatch(sentence,@"\d|Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|daily|weekly|every|الاحد|الاثنين|الثلاثاء|الاربعاء|الخميس|الجمعة|السبت|كل",RegexOptions.IgnoreCase))continue;
   if(!Regex.IsMatch(sentence,@"\b(is|are|has|have|uses?|used|named|called|operates?|held|contains?|transports?|carries|magnif(?:y|ies)|protects?|helps?|stores?|filters?|controls?|regulates?|retained|backed|can|manage|defines?|receives?|tracked|target|stored|takes?|every|must|never|code)\b|[:\d]|هو|هي|يستخدم|يتضمن|يحتوي|يسمي|موعد|كل|رمز|عدد|ممنوع",RegexOptions.IgnoreCase)&&!Regex.IsMatch(sentence,@"[.!?؟]$"))continue;
   // Explicitly absent source facts cannot be answered as though present.
   if(Regex.IsMatch(sentence,@"does not (?:specify|contain|include)|not (?:specified|provided|included)|cannot be determined|لا (?:يحدد|يتضمن|يحتوي)|غير (?:محدد|مذكور)",RegexOptions.IgnoreCase))continue;
   double score=matched.Sum(w=>Generic.Contains(w)?1.0:3.0)+lexical*3;
   if(Regex.IsMatch(question,@"\blaboratory\b|مختبر",RegexOptions.IgnoreCase)&&Regex.IsMatch(sentence,@"\blaboratory\b|مختبر",RegexOptions.IgnoreCase))score+=1;
   if(Regex.IsMatch(question,@"\buse[sd]?\b|يستخدم",RegexOptions.IgnoreCase)&&Regex.IsMatch(sentence,@"\buses?\b|يستخدم",RegexOptions.IgnoreCase))score+=1.5;
   if(identifier)score+=2;
   if(timing)score+=2;
   if(query.Contains("analyzer")&&Regex.IsMatch(sentence,@"\buses?\b",RegexOptions.IgnoreCase))score+=2;
   if(Regex.IsMatch(sentence,@"^its\b",RegexOptions.IgnoreCase))score+=.2;
   candidates.Add(new(sentence,score));
  }
  return candidates.OrderByDescending(c=>c.Score).ThenBy(c=>c.Text.Length).FirstOrDefault();
 }
 public static string? ArabicField(string sentence,string question){
  var q=Words(question);var profile=QuestionProfile.Read(question);
  Match Capture(string pattern)=>Regex.Match(sentence,pattern,RegexOptions.IgnoreCase);
  if(profile.Aspect=="identifier"||q.Contains("code")){
   var m=Capture(@"\b(?:code|identifier|asset ID|form|checklist)\s+(?:(?:is|of|named|called)\s+)?(?<v>[A-Z][A-Z0-9]*(?:[-_][A-Z0-9]+)+)\b");
   if(m.Success)return "الرمز: "+m.Groups["v"].Value+".";
  }
  if(q.Contains("analyzer")){
   var m=Capture(@"\buses?\s+(?:the\s+)?(?:fictional\s+)?(?:analy[sz]er\s+)?(?<v>[A-Z][A-Za-z0-9_-]*(?:\s+[A-Z0-9][A-Za-z0-9_-]*){0,3})(?:,|\.)");
   if(m.Success){
    var asset=Capture(@"\basset ID\s+(?<v>[A-Za-z0-9_-]+)");
    return "الجهاز: "+m.Groups["v"].Value+(asset.Success?". رقم الأصل: "+asset.Groups["v"].Value:"")+".";
   }
  }
  if(q.Contains("middleware")||q.Contains("coordinator")||Regex.IsMatch(question,@"\bname\b|اسم",RegexOptions.IgnoreCase)){
   var m=Capture(@"\b(?<label>middleware service|project coordinator|LIS)\s+(?:is\s+)?(?:named|called)?\s*(?<v>[A-Z][A-Za-z0-9_-]*(?:\s+[A-Z][A-Za-z0-9_-]*){0,3})(?:[.,]|$)");
   if(m.Success)return (m.Groups["label"].Value.Equals("project coordinator",StringComparison.OrdinalIgnoreCase)?"المنسق":m.Groups["label"].Value.Equals("LIS",StringComparison.OrdinalIgnoreCase)?"نظام LIS":"الخدمة الوسيطة")+": "+m.Groups["v"].Value+".";
  }
  if(profile.Aspect is "date" or "interval"||q.Contains("retention")){
   var m=Capture(@"\b(?:held|backed up)\s+every\s+(?<day>Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday)\s+at\s+(?<time>\d{1,2}:\d{2}\s*[AP]M)");
   if(m.Success){
    var days=new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase){{"Sunday","الأحد"},{"Monday","الاثنين"},{"Tuesday","الثلاثاء"},{"Wednesday","الأربعاء"},{"Thursday","الخميس"},{"Friday","الجمعة"},{"Saturday","السبت"}};
    return "الموعد: كل "+days[m.Groups["day"].Value]+" الساعة "+m.Groups["time"].Value+".";
   }
   m=Capture(@"\bretained\s+for\s+(?<v>\d+)\s+(?<unit>days?|weeks?|months?|years?)");
   if(m.Success)return "مدة الاحتفاظ: "+m.Groups["v"].Value+" "+Unit(m.Groups["unit"].Value)+".";
  }
  if(q.Contains("target")||q.Contains("turnaround")||q.Contains("duration")){
   var spans=Regex.Matches(sentence,@"(?<v>\d+(?:\.\d+)?)\s+(?<unit>minutes?|hours?|days?)\s+for\s+(?<subject>[\p{L} ]+?)(?=,|\.|$)",RegexOptions.IgnoreCase);
   var wanted=q.Where(x=>!Generic.Contains(x)).ToArray();
   var best=spans.Cast<Match>().OrderByDescending(m=>Words(m.Groups["subject"].Value).Count(wanted.Contains)).FirstOrDefault();
   if(best!=null&&Words(best.Groups["subject"].Value).Any(wanted.Contains))return "المدة المستهدفة ("+best.Groups["subject"].Value+"): "+best.Groups["v"].Value+" "+Unit(best.Groups["unit"].Value)+".";
  }
  return null;
 }
 static string Unit(string text)=>text.ToLowerInvariant().TrimEnd('s') switch{"minute"=>"دقيقة","hour"=>"ساعة","day"=>"يومًا","week"=>"أسبوعًا","month"=>"شهرًا","year"=>"سنة",_=>text};

}
