using System.Text;using System.Text.RegularExpressions;
namespace LabMind;
public sealed record QuestionProfile(string Aspect,string[] Words){
 public static string Normalize(string s)=>Regex.Replace(s.Normalize(NormalizationForm.FormKC).ToLowerInvariant(),@"[\u064b-\u065f\u0670\u0640]","").Replace('أ','ا').Replace('إ','ا').Replace('آ','ا').Replace('ى','ي');
 static bool Has(string q,string pattern)=>Regex.IsMatch(q,pattern,RegexOptions.IgnoreCase);
 public static QuestionProfile Read(string question){
  var q=Normalize(question);string aspect=
   Has(q,@"\bsummari[sz]e\b|\bsummary\b|overview|main points|document about|file about|about this (?:file|document)|محتوي الملف|محتوى الملف|لخص|ملخص|عن شو.*ملف|عن ماذا.*ملف|موضوع الملف|احكيلي عن الملف")?"summary":
   Has(q,@"compare|difference|distinction|how (?:are|is) .{1,150} different|differs? from|different (?:from|than|to)|versus|\bvs\b|الفرق|قارن|كيف يختلف|كيف تختلف")?"comparison":
   Has(q,@"stand for|abbreviat|acronym|known as|المعروف باسم|اختصار|مختصر|معني.*[a-z]")||Regex.IsMatch(question,@"(?i:\bwhat does\s+)[A-Z][A-Z0-9-]{1,12}(?i:\s+mean\b)")?"expansion":
   Has(q,@"^(?:why|لماذا|ليش)\b")&&!Has(q,@"\b(need|order|take)\b.*\b(test|screen)\b|ليش.*(بطلب|طلب|بنعمل|اعمل|بدي|بيطلب)|لماذا.*(?:نحتاج|احتاج|يطلب|نقوم|يجرى|نجري|يتم اجراء).*(?:فحص|تحليل)")?"explanation":
   Has(q,@"risk|complication|disadvantage|مخاطر|اضرار|سلبيات")?"risk":
   Has(q,@"prepare|fasting|collection instructions|كيف.*(اجمع|اتحضر|احضر)|صيام|تحضير|استعد")?"preparation":
   Has(q,@"results? mean|interpret|indicate|suggest|signify|يدل|يشير|\bhigh\b|\blow\b|\bpositive\b|\bnegative\b|reference range|نتائج|نتيجة|مرتفع|منخفض|مرجعي|المجال الطبيعي")?"results":
   Has(q,@"who.*(owner|contact|responsible|lead|coordinate|in charge)|owner|contact|coordinator|مين.*(مسؤول|صاحب)|من المسؤول|من مسؤول|المسؤول|مسؤول|منسق|صاحب")?"owner":
   Has(q,@"when|date|schedule|deadline|متي|موعد|تاريخ")?"date":
   Has(q,@"how often|how (?:many|long).*(days|weeks|months|years)|interval|frequency|كل كم|كم.*(يوم|فترة|مدة)|كم مرة|فترة|تكرار|مراجعة")?"interval":
   Has(q,@"how many|how much|number of|amount of|^\s*(?:ما|كم|شو)?\s*عدد|قديش|كم عدد|كمية|كم .*في")?"quantity":
   Has(q,@"restriction|must not|do not|should not|limit|maximum|minimum|تعليمات|الممنوع|ممنوع|الحد الاقصي|الحد الادني|حدود|لا يجب|لا تسخن")?"restriction":
   Has(q,@"what.*code|which.*code|verification marker|inventory marker|identifier|رمز|كود|معرف")?"identifier":
   Has(q,@"calculation|calculat|comput|formula|حساب|يحسب|معادلة")?"calculation":
   Has(q,@"breakdown product|ناتج تكسير")?"explanation":
   Has(q,@"what.*mean|means|ما المقصود|شو يعني|شو معناتو|شو معناه|ايش يعني|معني|معنى")?"definition":
   Has(q,@"why.*(need|order|take).*(test|screen)|used for|help determine|help identify|help find|purpose|benefit|الغرض|\b(?:هدف|الهدف|اهداف|الاهداف)\b|فائدة|فوائد|ليش.*(بطلب|طلب|بنعمل|اعمل|بدي|بيطلب)|ليش.*(فحص|تحليل)|لماذا.*(?:نحتاج|احتاج|يطلب|نقوم|يجرى|نجري|يتم اجراء).*(?:فحص|تحليل)|(?:فحص|تحليل|اختبار).{0,35}يستخدم|يستخدم.{0,35}(?:فحص|تحليل|اختبار)|استخدام|يشخص")?"purpose":
   Has(q,@"^(what|which).*(protein|substance|chemical|analyte|enzyme|hormone|pigment).*(test|measure|check|marker|assess)")?"measurement":
   Has(q,@"^(what|which).*(components|proteins|substances).*(contribute|ratio|composed|made of)|ما.*البروتينات.*(نسبة|حساب)")?"components":
   Has(q,@"cause|why|because|relat|useful|marker|لماذا|ليش|سبب|اسباب|يرتبط|علاقة")?"explanation":
   Has(q,@"^where\b|^which (?:organ|gland)\b|^اين\b|^وين\b|^(?:اي|ما) (?:عضو|غدة)\b")?"location":
   Has(q,@"what does .{1,85} do\b|role|function|responsible|regulat|control|produc(?:e[ds]?|ing|tion)|synthesi|makes?|break.*down|transport|carry|ينظم|يتحكم|ينتج|وظيف|شغلته|شغلتها|شغله|بيعمل|بتساعد|بفيد|بساعد|يساعد|تساعد|دور")?"function":
   Has(q,@"where|\borgan\b|gland|located|found|carried by|يحمل|عضو|غدة|وين|اين|مكان|يوجد")?"location":
   Has(q,@"distinguish|differentiat|classif|types|kinds|populations|components|parts|elements|three steps|انواع|أنواع|مكونات|اجزاء")?"classification":
   Has(q,@"features|characteristic|propert(?:y|ies)|inspected|describes?|summari[sz]ed|size|shape|صفات|خصائص|شكل|حجم|يلخص|يصف|ما الذي يتم فحصه")?"properties":
   Has(q,@"genetic change|gene change|rearrange|تغير.*جيني")?"genetic":
   Has(q,@"measure|count|assess|quantif|evaluate|look for|detect|check|show|identify|يحدده|يقيس|بقيس|بفحص|بيفحص|يعد|يكشف|قياس|يبحث")?"measurement":
   Has(q,@"example|مثال|امثلة")?"examples":
   Has(q,@"how to|way to|ways to|\bcope\b|steps|procedure|كيف|خطوات|طريقة")?"procedure":"definition";
  var ignored=new HashSet<string>("what which how why does do is are the a an of in and or for to by from your you it this that test testing blood please explain tell more about kind type substance assessed quantified measure measured mean means meaning stand stands abbreviation acronym define definition use used uses called levels level ما ماذا هو هي هل كيف لماذا من في علي عن الي شو اي فحص تحليل الذي التي اريد بدي".Split(' '));
  var words=Regex.Matches(q,@"[\p{L}\d-]{3,}").Select(m=>m.Value).Where(v=>!ignored.Contains(v)).ToList();
  var map=new Dictionary<string,string>{
   ["مكونات"]="components parts steps",["المكونات"]="components parts steps",["components"]="components parts steps",["مخزون"]="stored stores storage",["يرتبط"]="related binds",["تجلط"]="clot clotting",["عظام"]="bones",["اسنان"]="teeth",["بنحتاج"]="need needs needed",["معدن"]="mineral",["غازات"]="oxygen carbon dioxide gas",["عضو"]="organ",["خلايا"]="cells",["بروتين"]="protein",["سكر"]="sugar",
   ["صفات"]="size shape number",["خصائص"]="size shape number",["حجم"]="size volume",["شكل"]="shape",["عدد"]="number count",
   ["تكرار"]="every interval frequency",["مراجعة"]="review interval",["فترة"]="interval period",["سائل"]="fluid",["عينة"]="sample specimen",
   ["الصيام"]="fasting",["الماء"]="water",["صيام"]="fasting",["اختصار"]="stands called known",["كود"]="code",["رمز"]="code marker",
   ["دواء"]="medicine drug",["الدواء"]="medicine drug",["الفضلات"]="waste",["فضلات"]="waste",["وراثي"]="gene chromosome",
   ["الكروموسومات"]="chromosomes size shape number",["وظيفة"]="helps carries transport",["وظيفته"]="helps carries transport",["البروتينات"]="proteins types",["عدوى"]="infection bacteria virus",["الهيموغلوبين"]="hemoglobin",["القلق"]="anxiety",["بروتوكول"]="protocol",["التهاب"]="inflammation",["ترسب"]="settle sedimentation",["ينظم"]="controls regulates",["انتاج"]="make production"
  };
  if(q.Contains("protect"))words.Add("protect");
  if(aspect=="explanation"&&Has(q,@"important|importance|benefits?|need|اهمية|بنحتاج|ضرور"))words.Add("need");
  if(aspect=="location"&&Has(q,@"produc|made|makes?|synthesi|ينتج|يصنع"))words.Add("production-location");
  if(Has(q,@"\bnegative\b|\bno\b|not found|سلبي|عدم وجود"))words.Add("negative");
  if(Has(q,@"vary|differ|يختلف|تختلف"))words.AddRange(new[]{"vary","different"});
  foreach(var pair in map)if(q.Contains(Normalize(pair.Key)))words.AddRange(pair.Value.Split(' '));
  if(aspect=="classification"){
   if(Has(q,@"\bthree\b|ثلاث"))words.Add("3");
   if(Has(q,@"\btwo\b|اثن"))words.Add("2");
  }
  return new(aspect,words.Distinct().ToArray());
 }
 public double Section(string section){
  var s=Normalize(section);
  bool intro=Has(s,@"^what (is|are)|introduction|overview|definition")&&!Has(s,@"used for|results|risk|prepare|happens");
  bool used=Has(s,@"used for|why do|purpose|scope and usage");
  bool risk=Has(s,@"risk|side effect");
  bool prep=Has(s,@"prepare|preparation|collection");
  bool result=Has(s,@"results mean|interpret|reference");
  if(Aspect=="definition"&&Has(s,@"\bresource\s+(?!content\b).+?-\s*content\b"))return 9;
  if(Aspect=="explanation"&&Words.Any(w=>w is "preparation" or "instructions" or "follow" or "تحضير" or "تعليمات" or "اتباع"))return prep?5:intro?4:0;
  if(Aspect=="purpose")return used?5:intro?2:result?-2:0;
  if(Aspect=="risk")return risk?6:intro?0:-1;
  if(Aspect=="preparation")return prep?6:Has(s,@"happens during")?2:intro?0:-1;
  if(Aspect=="results")return result?6:intro?1:0;
  if(Aspect=="procedure")return Has(s,@"how|cope|manage|steps")?6:Has(s,@"happens during")?4:intro?0:1;
  return intro?5:used?0:result||risk||prep||Has(s,@"happens during")?-3:1;
 }
 public double Sentence(string s){
  var n=Normalize(s);double score=Words.Count(w=>Regex.IsMatch(n,@"(?<![\p{L}\d])"+Regex.Escape(w)+@"(?:s|es)?(?![\p{L}\d])"))*.45;
  score+=Aspect switch{
   "results"=>(Words.Contains("negative")&&Has(n,@"\bnegative\b|\bno\b|not found|سلبي|عدم وجود"))?6:Has(n,@"may (?:mean|indicate|be a sign)|can (?:mean|indicate)|usually means|could mean|is a sign|قد يعني|قد يدل")?5:0,
   "comparison"=>Has(n,@"^.{1,90}?\b(is|are|means|refers to)\b|whereas|unlike|compared with|بينما|يعني")?5:0,
   "calculation"=>Has(n,@"difference|subtract|sum|formula|divid|calculat|compares|فارق|طرح|حساب")?6:0,
   "purpose"=>Has(n,@"used to|used for|used to|helps? .{0,30}(?:find|identify|detect|diagnos)|check for|يقيس|يستخدم|يكشف")?5:0,
   "measurement"=>Has(n,@"\b(tests?|count|panel|analysis|screen|screening)\b.{0,90}\b(measures?|checks?|counts?|looks? for|detects?|assesses?|find out)\b|يقيس|يبحث|يكشف")?4:0,
   "definition"=>Has(n,@"^.{1,85}?\b(is|are|means|refers to|called|known as)\b|يسمي|يسمى|هو|هي")?3:0,
   "expansion"=>Has(n,@"stands for|also called|known as|\([A-Z0-9-]{2,}\)")?5:Has(n,@"\bis\b")?1:0,
   "function"=>Has(n,@"\b(carries|carry|transports?|magnif(?:y|ies)|enlarges?|helps?|stores?|protects?|breaks?|digests?|responsible|essential|needed for|produces?|filters?|controls?|regulates?)\b|ينقل|يحمل|يساعد|يصنع|ينظم")?5:0,
   "explanation"=>(Words.Any(w=>w is "need" or "needs" or "needed")&&Has(n,@"\b(needed|required|essential|important|needs?|build|maintain|supports?)\b|keep .{0,30}(?:strong|healthy)"))?6:(Words.Any(w=>w is "vary" or "different")&&Has(n,@"\bmethods?\b|measurement techniques"))?6:(Words.Any(w=>w is "preparation" or "instructions" or "follow" or "تحضير" or "تعليمات" or "اتباع")&&Has(n,@"accurate|accuracy|reliable|reliability"))?6:(Words.Any(w=>w is "stored" or "stores" or "storage")&&Has(n,@"\b(stores?|stored|binds?)\b"))?6:Has(n,@"can determine|helps? determine|because|made during|formed when|produced when|broken down|breaking down|so that|therefore|same time|equal amounts|along with|caused by|causes|related|in response to|uses? .{0,40} to|needs? .{0,40} for|that's because|لأن|بسبب|نفس الوقت|معا")?5:0,
   "location"=>Words.Contains("production-location")&&Has(n,@"\b(made by|made in|produced|produces|makes)\b")?6:Has(n,@"\b(found|made|makes|produced|produces|releases?|carr(?:y|ies)|transports?|infects?|located|stored|kept|room|shelf|floor|location)\b|كبد|معدة|بنكرياس|كلي|رئ|نحاس|غرفة|موقع|رف")?4:0,
   "components"=>Has(n,@"compares|types of|consists|composed|made up|includes")?5:0,
   "classification"=>Has(n,@"includes|consists|components|parts|steps|each type|different types|types of|type of|categories|group|kinds|انواع|كل نوع")?5:0,
   "genetic"=>Has(n,@"fusion|fuses?|joins?|breaks?|chromosome|rearrange|يندمج|اندماج|كروموسوم")?5:0,
   "procedure"=>Has(n,@"relax|breath|talk|discuss|try|ask|listen|steps|instructions")?5:0,
   "properties"=>Has(n,@"\b(size|shape|volume|number|structure|appearance)\b|حجم|شكل|عدد|تركيب")?5:0,
   "quantity"=>Regex.IsMatch(n,@"\d")?4:0,
   "owner"=>Has(n,@"owner|contact|coordinator|responsible|led by|مسؤول|منسق|اسم")?5:0,
   "date"=>Has(n,@"date|deadline|scheduled|due|موعد|تاريخ|\d{4}[-/]\d{1,2}[-/]\d{1,2}")?5:0,
   "interval"=>Has(n,@"every|interval|frequency|daily|weekly|monthly|period|كل |فترة|يوم")?5:0,
   "restriction"=>Has(n,@"must|not|never|maximum|minimum|limit|do not|لا |ممنوع|يجب")?5:0,
   "identifier"=>Regex.IsMatch(n,@"[a-z]+[-_]\d|code|marker|identifier|رمز|كود")?4:0,
   _=>0
  };
  if(Aspect=="function"&&Has(n,@"^hormones are|^they control"))score-=3;
  if(Has(n,@"^other names|^last published|^version|github project page|source xref|copyright"))score-=10;
  return score;
 }
 public static List<string> Sentences(string text){
  text=Regex.Replace(text.Replace("\r",""),@"(?<!\n)\n(?!\n)"," ");
  return Regex.Split(text,@"(?<!\b[A-Za-z]\.)(?<=[.!?؟])\s+|\n\s*\n").Select(v=>v.Trim()).Where(v=>v.Length>8&&!Regex.IsMatch(v,@"^Other names|^(?:\d+\s+)?(?:what|how|why|when|where|who|which|is there|are there)\b[^?]*\?$",RegexOptions.IgnoreCase)).ToList();
 }
 public string? Table(string text){
  var rows=text.Split('\n').Where(l=>l.Contains('|')).Select(l=>l.Split('|').Select(v=>v.Trim()).ToArray()).ToList();
  if(rows.Count<2||rows[0].Length<2)return null;
  var header=rows[0];var data=rows.Skip(1).Where(v=>v.Length==header.Length).OrderByDescending(v=>Words.Count(w=>Normalize(string.Join(" ",v)).Contains(w))).FirstOrDefault();
  if(data==null)return null;
  string pattern=Aspect switch{
   "quantity"=>@"count|quantity|number|amount|عدد|كمي",
   "interval"=>@"interval|review|frequency|period|days|فتر|مراجع|تكرار",
   "identifier"=>@"code|marker|identifier|رمز|كود|معرف",
   "owner"=>@"owner|contact|coordinator|responsible|مسؤول|منسق",
   "date"=>@"date|deadline|schedule|موعد|تاريخ",
   _=>"^$"
  };
  int column=Array.FindIndex(header,h=>Regex.IsMatch(Normalize(h),pattern));
  if(column<0)return null;
  return header[column]+": "+data[column];
 }
 public string Extract(string text,int maximum=620,bool expand=true){
  var field=Table(text);if(field!=null)return field;
  if(Aspect=="summary")return string.Join(" ",Sentences(text).Take(2));
  var units=Sentences(text);if(units.Count==0)return text.Trim();
  if(units.Count>1&&Regex.IsMatch(units[0],@"^[a-z]"))units.RemoveAt(0);
  if(units.Count==0)return "";
  var ranked=units.Select((s,i)=>(s,i,score:Sentence(s))).OrderByDescending(x=>x.score).ThenBy(x=>x.i).ToList();
  var chosen=new HashSet<int>{ranked[0].i};if(Aspect=="comparison"&&ranked.Count>1)chosen.Add(ranked[1].i);int first=ranked[0].i;
  if(first>0&&Regex.IsMatch(units[first],@"^(it|they|this|these|its|that's|because of this)\b",RegexOptions.IgnoreCase))chosen.Add(first-1);
  // A measurement of "this hormone/protein" needs its antecedent, even inside a sentence.
  if(first>0&&Regex.IsMatch(units[first],@"\b(?:this|that|these|those)\s+(?:hormones?|proteins?|enzymes?|substances?|cells?)\b",RegexOptions.IgnoreCase))
   for(int j=Math.Max(0,first-2);j<first;j++)chosen.Add(j);
  if(expand&&(Aspect=="definition"||(Aspect=="explanation"&&ranked[0].score<5))&&first==0&&units.Count>1&&chosen.Count<2)chosen.Add(1);

  // Preserve numbered/bulleted details where the source introduces an explicit list.
  if(units[first].TrimEnd().EndsWith(':')&&first+1<units.Count)chosen.Add(first+1);
  var output=string.Join(" ",chosen.Order().Select(i=>units[i]));
  if(output.Length>maximum&&chosen.Count>1)output=units[first];
  return output;
 }
}
