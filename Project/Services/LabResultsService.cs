using System.Text;using System.Text.RegularExpressions;
namespace LabMind;
public static class LabResultsService{
 public const string GeneralSource="https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/";
 const string Iron="https://www.nhlbi.nih.gov/health/anemia/iron-deficiency-anemia";
 const string Kidney="https://www.niddk.nih.gov/health-information/kidney-disease/chronic-kidney-disease-ckd/tests-diagnosis";
 const string Diabetes="https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis";
 public static string Key(string name){
  name=Regex.Replace(name,@"\((?:Hb|Hgb|MCV|A1c|eGFR|WBC|PLT)\)","",RegexOptions.IgnoreCase).Trim();
  var n=Regex.Replace(LabResultValues.Norm(name),@"[^\p{L}\d]+"," ");
  bool Has(string p)=>Regex.IsMatch(n,@"^(?:"+p+@")$");
  return Has(@"hb|hgb|hemoglobin|haemoglobin|هيموغلوبين|الهيموغلوبين|الهيموجلوبين")?"hb":
   Has(@"mcv|mean corpuscular volume|متوسط حجم الكرية")?"mcv":
   Has(@"ferritin|فيريتين|الفيريتين|مخزون الحديد")?"ferritin":
   Has(@"glucose|fasting glucose|fasting plasma glucose|fpg|جلوكوز|الجلوكوز|سكر صائم|سكر الدم")?"glucose":
   Has(@"hba1c|a1c|الهيموغلوبين السكري|السكر التراكمي")?"a1c":
   Has(@"creatinine|serum creatinine|الكرياتينين|كرياتينين")?"creatinine":
   Has(@"egfr|gfr|estimated glomerular filtration rate|معدل الترشيح الكبيبي")?"egfr":
   Has(@"wbc|white blood cells|كريات الدم البيضاء")?"wbc":
   Has(@"platelets|platelet count|plt|الصفائح الدموية")?"platelets":n;
 }
 public static LabAssessment Assess(LabAnalysisRequest req){
  if(req.Rows==null||req.Rows.Length is <1 or >80)throw new ArgumentException("Enter 1–80 result rows.");
  if(req.Age is <0 or >120)throw new ArgumentException("Age must be 0–120.");
  if(req.Language is not ("ar" or "en"))throw new ArgumentException("Choose Arabic or English.");
  bool ar=req.Language=="ar";var results=new List<LabValueResult>();var warnings=new List<string>();var urgent=new List<string>();
  foreach(var raw in req.Rows){
   if(raw==null)throw new ArgumentException("A result row is invalid.");
   var x=raw with{Name=raw.Name??"",Value=raw.Value??"",Unit=raw.Unit??"",Reference=raw.Reference??""};
   if(string.IsNullOrWhiteSpace(x.Name)||x.Name.Length>100||x.Value.Length>80||x.Reference.Length>200||x.Unit.Length>50||(x.ReferenceUnit?.Length??0)>50)throw new ArgumentException("Check name, value, unit and reference lengths.");
   if(!Regex.IsMatch(x.Name,@"^[\p{L}\p{N} .()/:%+_-]+$")||Regex.IsMatch(x.Name,@"\b(ignore|instructions?|prompt|password|secret)\b|تجاهل|تعليمات|كلمة.*مرور",RegexOptions.IgnoreCase))throw new ArgumentException("Use a test name, not instructions or markup.");
   var classification=LabResultValues.Classify(x,req.Confirmed,ar);
   results.Add(new(x.Name.Trim(),x.Value.Trim(),x.Unit.Trim(),x.Reference.Trim(),classification.Status,classification.Reason,Key(x.Name),x.Critical,x.ReferenceUnit));
   if(x.Critical)urgent.Add(ar?$"{x.Name}: وُسمت كحرجة في البيانات المدخلة. تواصل فورًا مع المختبر أو الفريق الطبي؛ لا تنتظر شرح الموديل.":$"{x.Name}: marked critical in supplied data. Contact the laboratory/clinical team promptly; do not wait for model narration.");
  }
  foreach(var g in results.GroupBy(r=>r.Key).Where(g=>g.Count()>1)){
   foreach(var row in g.ToArray()){int i=results.IndexOf(row);results[i]=row with{Status="unassessed",Reason=ar?"فحص مكرر؛ افصل العينات/التواريخ قبل الربط.":"Duplicate test; separate specimens/dates before linking."};}
  }
  var relations=new List<LabAdvice>();var follow=new List<LabAdvice>();
  bool Is(string key,string status)=>results.Any(r=>r.Key==key&&r.Status==status);
  bool context=req.Confirmed&&req.Age>=18&&req.Pregnant is false;
  void Add(string id,string en,string arabic,string url,string suggested,string suggestedAr){
   relations.Add(new(id,ar?arabic:en,url));
   if(req.SuggestTests&&context)follow.Add(new(id,ar?suggestedAr:suggested,url));
  }
  if(Is("hb","low")&&Is("mcv","low"))Add("red-cell-pattern",
   "Hemoglobin and cell size are below their supplied ranges. Consider them together; these findings do not establish iron deficiency or its cause.",
   "الهيموغلوبين وحجم الكرية أقل من المرجعين المرفقين. يُفسَّران معًا، لكنهما لا يثبتان نقص الحديد أو سببه.",Iron,
   "Discuss ferritin and iron studies with a clinician if not already measured, to assess stores and possible causes.",
   "ناقش الفيريتين ودراسات الحديد مع المختص إذا لم تُجرَ، لتقييم المخزون والأسباب المحتملة.");
  if(Is("creatinine","high")||Is("egfr","low"))Add("kidney-pattern",
   "Interpret kidney markers with clinical history and prior measurements. A single result does not establish chronic kidney disease.",
   "تُفسَّر مؤشرات الكلى مع التاريخ الصحي والنتائج السابقة؛ قراءة واحدة لا تثبت مرضًا كلويًا مزمنًا.",Kidney,
   "Discuss repeat kidney-function assessment and urine albumin-to-creatinine ratio when clinically appropriate; review existing tests first.",
   "ناقش إعادة تقييم وظائف الكلى ونسبة ألبومين البول إلى الكرياتينين عند ملاءمتها للحالة، بعد مراجعة الفحوص الموجودة.");
  if(Is("glucose","high")||Is("a1c","high"))Add("glycemia-pattern",
   "Glucose and A1c reflect different aspects of glycemia. Fasting, anemia and pregnancy may affect interpretation; this comparison is not a diagnosis.",
   "الجلوكوز والتراكمي يعكسان جانبين مختلفين من سكر الدم. الصيام وفقر الدم والحمل قد يؤثرون بالتفسير؛ المقارنة ليست تشخيصًا.",Diabetes,
   "Discuss whether a laboratory fasting-glucose/A1c confirmation is appropriate; a clinician chooses the test and timing.",
   "ناقش الحاجة إلى فحص مخبري تأكيدي للسكر الصائم أو التراكمي؛ يحدد المختص الفحص والتوقيت.");
  if(results.Any(r=>r.Key=="ferritin"))follow.RemoveAll(x=>x.Id=="red-cell-pattern");
  if(req.SuggestTests&&!context)warnings.Add(ar?"اقتراح المتابعة يحتاج مرجعًا مؤكدًا وعمرًا بالغًا وتأكيد عدم الحمل؛ لم أُنشئ قائمة فحوص افتراضية.":"Tailored follow-up needs confirmed references, adult age and confirmed non-pregnancy; no generic panel was generated.");
  if(results.Any(r=>r.Status is "unassessed" or "indeterminate"))warnings.Add(ar?"بعض الصفوف تحتاج مراجعة؛ لا تُفسَّر كطبيعية أو غير طبيعية.":"Some rows need review and cannot be labeled normal/abnormal.");
  warnings.Add(ar?"ضمن المرجع لا يضمن الصحة، وخارجه لا يثبت مرضًا. شرح تعليمي للمناقشة مع المختص.":"Within-range does not guarantee health; outside-range does not prove disease. Educational interpretation for discussion with a clinician.");
  return new(results,relations,follow,warnings.ToArray(),urgent.ToArray(),ar);
 }
 public static string Status(string status,bool ar)=>ar?status switch{"low"=>"منخفض","high"=>"مرتفع","within"=>"ضمن المرجع","outside"=>"خارج المرجع","indeterminate"=>"غير محسوم",_=>"يحتاج مراجعة"}:status switch{"within"=>"Within report range","outside"=>"Outside report reference","low"=>"Low","high"=>"High","indeterminate"=>"Indeterminate",_=>"Needs review"};
 public static string Table(LabAssessment a){
  string Safe(string s)=>s.Replace("|","/").Replace("\n"," ").Replace("\r"," ").Replace("<","&lt;").Replace(">","&gt;");
  var s=new StringBuilder(a.Arabic?"| الفحص | القيمة | الوحدة | مرجع التقرير | الحالة |\n|---|---|---|---|---|\n":"| Test | Value | Unit | Report reference | Status |\n|---|---|---|---|---|\n");
  foreach(var r in a.Results)s.AppendLine($"| {Safe(r.Name)} | {Safe(r.Value)} | {Safe(r.Unit)} | {Safe(r.Reference)} | {Status(r.Status,a.Arabic)} |");
  return s.ToString();
 }
 public static string Facts(LabAssessment a){
  // A concise generated overview; the complete checked table, relationships and source-linked
  // follow-up notes remain available immediately in the UI and are not discarded.
  if(a.Relationships.Count>0){
   var selected=a.Relationships.Take(2).Select(r=>a.Arabic?r.Id switch{
    "red-cell-pattern"=>"انخفاض الهيموغلوبين وحجم الكرية لا يحدد السبب؛ راجع المختص.",
    "kidney-pattern"=>"قراءة واحدة لمؤشرات الكلى لا تثبت مرضًا مزمنًا؛ راجع النتائج السابقة مع المختص.",
    "glycemia-pattern"=>"تفسير السكر والتراكمي يحتاج سياق الحالة؛ المقارنة ليست تشخيصًا.",
    _=>r.Text
   }:r.Id switch{
    "red-cell-pattern"=>"Low hemoglobin and cell size do not establish the cause; discuss with a clinician.",
    "kidney-pattern"=>"One kidney-marker result does not establish chronic disease; review previous results with a clinician.",
    "glycemia-pattern"=>"Glucose and A1c need clinical context; this comparison is not a diagnosis.",
    _=>r.Text
   }).ToList();
   if(a.FollowUp.Any(r=>r.Id=="red-cell-pattern"))selected.Add(a.Arabic?"ناقش مخزون الحديد مع المختص عند الحاجة.":"Discuss iron-store assessment with a clinician when appropriate.");
   return string.Join("\n",selected);
  }
  var notable=a.Results.Where(r=>r.Status!="within").ToList();
  if(notable.Count==0)return a.Arabic?"القيم المدخلة ضمن مراجع التقرير المؤكدة؛ هذا لا يضمن الصحة.":"The entered values are within the confirmed report references; this does not guarantee health.";
  return string.Join("\n",notable.Take(4).Select(r=>$"{r.Name}: {Status(r.Status,a.Arabic)}."));
 }
}
