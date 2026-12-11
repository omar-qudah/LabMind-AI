using System.Text;using System.Text.RegularExpressions;
namespace LabMind;
public static class LabResultsService{
 public const string GeneralSource="https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/";
 const string Iron="https://www.nhlbi.nih.gov/health/anemia/iron-deficiency-anemia";
 const string Kidney="https://www.niddk.nih.gov/health-information/kidney-disease/chronic-kidney-disease-ckd/tests-diagnosis";
 const string Diabetes="https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis";
 public static string Key(string name){
  name=Regex.Replace(name,@"\b(?:serum|blood|plasma)\s+level\b|,|\b(?:serum|plasma)\b"," ",RegexOptions.IgnoreCase).Trim();
  name=Regex.Replace(name,@"\((?:Hb|Hgb|MCV|A1c|eGFR|WBC|PLT)\)","",RegexOptions.IgnoreCase).Trim();
  var n=Regex.Replace(Regex.Replace(LabResultValues.Norm(name),@"[^\p{L}\d]+"," "),@"\s+"," ").Trim();
  bool Has(string p)=>Regex.IsMatch(n,@"^(?:"+p+@")$");
  return Has(@"hb|hgb|hemoglobin|haemoglobin|هيموغلوبين|الهيموغلوبين|الهيموجلوبين")?"hb":
   Has(@"mcv|mean corpuscular volume|متوسط حجم الكرية")?"mcv":
   Has(@"ferritin|فيريتين|الفيريتين|مخزون الحديد")?"ferritin":
   Has(@"glucose|fasting glucose|fasting plasma glucose|fpg|جلوكوز|الجلوكوز|سكر صائم|سكر الدم")?"glucose":
   Has(@"hb a1c glycosylated hb|hb a1c glycosylated hb blood|hb a1c|hba1c|a1c|الهيموغلوبين السكري|السكر التراكمي")?"a1c":
   Has(@"cholesterol total|total cholesterol|cholesterol|الكوليسترول الكلي")?"cholesterol":
   Has(@"hdl cholesterol|hdl|الكوليسترول الجيد")?"hdl":
   Has(@"ldl cholesterol|ldl|الكوليسترول الضار")?"ldl":
   Has(@"triglycerides|triglyceride|الدهون الثلاثية")?"triglycerides":
   Has(@"uric acid|حمض اليوريك|حمض البول")?"uricacid":
   Has(@"urea|اليوريا|يوريا")?"urea":
   Has(@"bun|blood urea nitrogen|نيتروجين اليوريا")?"bun":
   Has(@"alt|alanine aminotransferase")?"alt":
   Has(@"ast|aspartate aminotransferase")?"ast":
   Has(@"tsh|thyroid stimulating hormone")?"tsh":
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
   if(string.IsNullOrWhiteSpace(x.Name)||x.Name.Length>100||x.Value.Length>80||x.Reference.Length>200||x.Unit.Length>50||(x.ReferenceUnit?.Length??0)>50||(x.ReferenceNotes?.Length??0)>1200)throw new ArgumentException("Check name, value, unit and reference lengths.");
   if(!Regex.IsMatch(x.Name,@"^[\p{L}\p{N} .()/:%+_-]+$")||Regex.IsMatch(x.Name,@"\b(ignore|instructions?|prompt|password|secret)\b|تجاهل|تعليمات|كلمة.*مرور",RegexOptions.IgnoreCase))throw new ArgumentException("Use a test name, not instructions or markup.");
   var classification=LabResultValues.Classify(x,req.Confirmed,ar);
   results.Add(new(x.Name.Trim(),x.Value.Trim(),x.Unit.Trim(),x.Reference.Trim(),classification.Status,classification.Reason,Key(x.Name),x.Critical,x.ReferenceUnit,x.ReferenceNotes));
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
  var details=results.Select(r=>Detail(r,ar)).ToList();
  return new(results,relations,follow,warnings.ToArray(),urgent.ToArray(),ar,details);
 }
 public static string Status(string status,bool ar)=>ar?status switch{"low"=>"منخفض","high"=>"مرتفع","within"=>"ضمن المرجع","outside"=>"خارج المرجع","indeterminate"=>"غير محسوم",_=>"يحتاج مراجعة"}:status switch{"within"=>"Within report range","outside"=>"Outside report reference","low"=>"Low","high"=>"High","indeterminate"=>"Indeterminate",_=>"Needs review"};
 public static string Table(LabAssessment a){
  string Safe(string s)=>s.Replace("|","/").Replace("\n"," ").Replace("\r"," ").Replace("<","&lt;").Replace(">","&gt;");
  var s=new StringBuilder(a.Arabic?"| الفحص | القيمة | الوحدة | مرجع التقرير | الحالة |\n|---|---|---|---|---|\n":"| Test | Value | Unit | Report reference | Status |\n|---|---|---|---|---|\n");
  foreach(var r in a.Results)s.AppendLine($"| {Safe(r.Name)} | {Safe(r.Value)} | {Safe(r.Unit)} | {Safe(r.Reference)} | {Status(r.Status,a.Arabic)} |");
  return s.ToString();
 }

 public static LabAdvice Detail(LabValueResult r,bool ar){
  const string Lipids="https://medlineplus.gov/lab-tests/cholesterol-levels/";
  var (en,arabic,url)=r.Key switch{
   "a1c"=>("A1c reflects average blood glucose over roughly three months. Conditions affecting red-cell lifespan can affect interpretation.","السكر التراكمي يعكس متوسط سكر الدم خلال نحو ثلاثة أشهر. الحالات المؤثرة في عمر الكريات قد تؤثر في تفسيره.",Diabetes),
   "urea"=>("Urea is related to protein breakdown and kidney excretion. Hydration and other factors affect it; urea is not the same quantity as BUN.","اليوريا ناتج مرتبط بتكسير البروتين وإطراح الكلى، وتتأثر بالسوائل وعوامل أخرى. ليست نفس كمية نيتروجين اليوريا BUN.",Kidney),
   "bun"=>("BUN measures nitrogen in urea. It is not interchangeable with a serum urea value.","BUN يقيس النيتروجين الموجود في اليوريا ولا يُستبدل مباشرة بقيمة اليوريا.",Kidney),
   "creatinine"=>("Creatinine is a muscle waste product used in kidney assessment. Muscle mass matters; a value in range alone does not prove normal kidney function.","الكرياتينين ناتج فضلات العضلات ويُستخدم في تقييم الكلى. يتأثر بكتلة العضلات؛ وجوده ضمن المرجع وحده لا يثبت سلامة وظائف الكلى.",Kidney),
   "egfr"=>("eGFR estimates kidney filtration. Trends and urine albumin provide context; one result does not establish chronic kidney disease.","eGFR يقدّر ترشيح الكلى ويُقرأ مع تطور النتائج وألبومين البول؛ قراءة واحدة لا تثبت مرضًا كلويًا مزمنًا.",Kidney),
   "cholesterol"=>("Total cholesterol summarizes cholesterol carried by several lipoproteins. Interpret with LDL, HDL and cardiovascular risk.","الكوليسترول الكلي يجمع الكوليسترول المحمول في عدة بروتينات دهنية، ويُفسر مع LDL وHDL وعوامل خطورة القلب.",Lipids),
   "hdl"=>("HDL helps carry cholesterol away from tissues. Protection categories describe a target, not a diagnosis; cardiovascular risk requires the full profile and clinical history.","HDL يساعد في نقل الكوليسترول بعيدًا عن الأنسجة. فئات الحماية في التقرير تصف هدفًا وليست تشخيصًا؛ تقييم خطورة القلب يحتاج بقية الدهون والتاريخ الصحي.",Lipids),
   "ldl"=>("LDL is relevant to plaque risk. The individual treatment goal may differ from the printed target.","LDL يرتبط بخطر تراكم اللويحات. الهدف العلاجي للشخص قد يختلف عن الهدف المطبوع في التقرير.",Lipids),
   "triglycerides"=>("Triglycerides are blood fats affected by meals, metabolic factors and medications; interpret alongside the lipid profile.","الدهون الثلاثية أحد أنواع دهون الدم وتتأثر بالطعام وعوامل الاستقلاب والأدوية وتُقرأ مع بقية الدهون.",Lipids),
   "uricacid"=>("Uric acid results from purine breakdown. A blood level alone does not diagnose or exclude gout.","حمض اليوريك ينتج عن تكسير البيورينات. قراءة الدم وحدها لا تشخص النقرس ولا تستبعده.","https://medlineplus.gov/lab-tests/uric-acid-test/"),
   "hb"=>("Hemoglobin carries oxygen. Low values need the blood count and clinical context; this alone does not identify the cause.","الهيموغلوبين يحمل الأكسجين. انخفاضه يُقيّم مع تعداد الدم والسياق الصحي ولا يحدد السبب وحده.",Iron),
   "mcv"=>("MCV describes average red-cell size. Read it with hemoglobin and the rest of the blood count.","MCV يصف متوسط حجم كريات الدم الحمراء ويُقرأ مع الهيموغلوبين وبقية تعداد الدم.",Iron),
   "ferritin"=>("Ferritin helps assess iron stores but inflammation can affect it.","الفيريتين يساعد في تقييم مخزون الحديد لكنه يتأثر بالالتهاب.",Iron),
   "glucose"=>("Glucose measures blood sugar at sampling. Fasting and symptoms matter; this comparison is not a diagnosis.","الجلوكوز يقيس سكر الدم وقت العينة. الصيام والأعراض مهمان؛ المقارنة وحدها ليست تشخيصًا.",Diabetes),
   "wbc"=>("White cells participate in immune defense. Interpret with the differential and symptoms.","كريات الدم البيضاء تشارك في الدفاع المناعي ويُفسر عددها مع العد التفريقي والأعراض.","https://medlineplus.gov/lab-tests/complete-blood-count-cbc/"),
   "platelets"=>("Platelets help blood clot. Interpret with bleeding history and the blood count.","الصفائح تساعد على تخثر الدم ويُقرأ عددها مع تاريخ النزف وبقية تعداد الدم.","https://medlineplus.gov/lab-tests/complete-blood-count-cbc/"),
   "alt" or "ast"=>("This enzyme is used in liver assessment; an isolated change does not identify a cause.","يُستخدم هذا الإنزيم في تقييم الكبد؛ التغير المنفرد لا يحدد السبب.","https://medlineplus.gov/lab-tests/liver-function-tests/"),
   "tsh"=>("TSH helps assess thyroid regulation. Free T4, medications and clinical context may be needed.","TSH يساعد في تقييم تنظيم الغدة الدرقية وقد يحتاج تفسيره إلى T4 الحر والأدوية والسياق الصحي.","https://medlineplus.gov/lab-tests/tsh-thyroid-stimulating-hormone-test/"),
   _=>("Only a report-reference comparison is available; no unsupported medical interpretation was added.","المتاح لهذا الفحص مقارنة بمرجع التقرير فقط؛ لم أضف تفسيرًا طبيًا غير موثق.",GeneralSource)
  };
  string measured=ar?$"{r.Name}: القيمة {r.Value} {r.Unit}؛ {Status(r.Status,true)} مقارنة بمرجع التقرير {r.Reference}. ":$"{r.Name}: {r.Value} {r.Unit}; {Status(r.Status,false)} compared with report reference {r.Reference}. ";
  if(r.Status is "unassessed" or "indeterminate")measured=ar?$"{r.Name}: لا يمكن حسم المقارنة. {r.Reason} ":$"{r.Name}: comparison unresolved. {r.Reason} ";
  return new(r.Key,measured+(ar?arabic:en),url);
 }
 public static string Facts(LabAssessment a){
  var within=a.Results.Count(r=>r.Status=="within");var outside=a.Results.Where(r=>r.Status is "high" or "low" or "outside").ToList();var review=a.Results.Count(r=>r.Status is "unassessed" or "indeterminate");
  var lines=new List<string>{a.Arabic?$"تمت مراجعة {a.Results.Count} فحوص؛ {within} ضمن المرجع و{outside.Count} خارج المرجع و{review} بحاجة للمراجعة.":$"Reviewed {a.Results.Count} tests: {within} within reference, {outside.Count} outside reference and {review} requiring review."};
  foreach(var r in outside.Take(2))lines.Add(a.Arabic?$"{r.Name}: {r.Value} {r.Unit}؛ {Status(r.Status,true)} مقارنة بمرجع التقرير {r.Reference}.":$"{r.Name}: {r.Value} {r.Unit}; {Status(r.Status,false)} compared with report reference {r.Reference}.");
  foreach(var rel in a.Relationships.Take(2))lines.Add(rel.Text);
  if(a.Results.Any(r=>r.Key=="hdl"))lines.Add(a.Arabic?"فئات حماية HDL أهداف للتقييم وليست تشخيصًا؛ تُقرأ مع بقية الدهون وخطورة القلب.":"HDL protection categories are targets, not a diagnosis; interpret with the lipid profile and cardiovascular risk.");
  if(a.Results.Any(r=>r.Key is "urea" or "creatinine" or "egfr"))lines.Add(a.Arabic?"مؤشرات الكلى تُقرأ مع النتائج السابقة والسياق الصحي؛ وجودها ضمن المرجع وحده لا يثبت سلامة الكلى.":"Kidney markers need previous results and clinical context; being within reference alone does not prove normal kidney function.");
  lines.Add(a.Arabic?"الشرح التفصيلي لكل فحص والمصادر متاحان أدناه؛ لا تغيّر دواءً بناءً على هذه المقارنة.":"Per-test explanations and sources are below; do not change medication based on this comparison.");
  return string.Join("\n",lines);
 }
}
