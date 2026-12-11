using System.Text.RegularExpressions;
namespace LabMind;
public record LabPreview(LabValueInput[] Rows,string[] Warnings,int UnparsedLines);
public static class LabReportParser{
 static string N(string s)=>Regex.Replace(LabResultValues.Norm(s),@"[^\p{L}\d]","");
 static string[] Fields(string line,char separator){
  var values=new List<string>();var value=new System.Text.StringBuilder();bool quote=false;
  for(int i=0;i<line.Length;i++){
   if(line[i]=='"'){if(quote&&i+1<line.Length&&line[i+1]=='"'){value.Append('"');i++;}else quote=!quote;}
   else if(line[i]==separator&&!quote){values.Add(value.ToString().Trim());value.Clear();}else value.Append(line[i]);
  }values.Add(value.ToString().Trim());return values.ToArray();
 }
 public static LabPreview Parse(string text){
  if(text.Length>100000)throw new ArgumentException("Paste up to 100,000 characters or choose a report file.");
  var rows=new List<LabValueInput>();int missed=0;
  // Report blocks: a result row followed by labelled reference categories.
  // The first (conventional) column stays paired with its own reference; SI values are not duplicated.
  var blocks=Blocks(text);
  if(blocks.Count>0){
   var expected=Regex.Match(text,@"Number\s+of\s+Tests\s*:?\s*(\d+)",RegexOptions.IgnoreCase);
   var warnings=new List<string>{"Verify extracted values, reference categories and units against the original report.","راجع القيم والوحدات وفئات المرجع مقابل التقرير الأصلي؛ الهدف الوقائي ليس تشخيصًا."};
   if(expected.Success&&int.Parse(expected.Groups[1].Value)!=blocks.Count)warnings.Add("Extracted row count differs from the report test count. Check for missing tests. عدد الصفوف لا يطابق عدد فحوص التقرير؛ راجع النواقص.");
   return new(blocks.ToArray(),warnings.ToArray(),expected.Success?Math.Abs(int.Parse(expected.Groups[1].Value)-blocks.Count):0);
  }int name=-1,result=-1,unit=-1,reference=-1,referenceUnit=-1,flag=-1;char delimiter='|';
  foreach(var raw in text.Replace("\r","").Split('\n')){
   var line=raw.Trim();if(line.Length==0)continue;
   char sep=line.Contains('|')?'|':line.Contains('\t')?'\t':',';
   var fields=Fields(line,sep);
   int Find(params string[] labels)=>Array.FindIndex(fields,f=>labels.Select(N).Contains(N(f)));
   int hName=Find("test","analyte","name","testname","الفحص","فحص","التحليل","اسم","اسمالفحص"),hResult=Find("result","value","النتيجة","نتيجة","القيمة","قيمة");
   if(hName>=0&&hResult>=0){
    name=hName;result=hResult;unit=Find("unit","units","الوحدة","وحدة");reference=Find("reference","referencerange","range","normalrange","المرجع","المجالالمرجعي","المدىالمرجعي");referenceUnit=Find("referenceunit","وحدةالمرجع");flag=Find("flag","flags","critical","حرج","علامة");delimiter=sep;continue;
   }
   if(name>=0){
    fields=Fields(line,delimiter);
    string Get(int i)=>i>=0&&i<fields.Length?fields[i]:"";
    if(fields.Length>Math.Max(name,result)&&!Regex.IsMatch(line,@"^[| :\-]+$")){
     var v=Get(result);if(Regex.IsMatch(v,@"\d|positive|negative|reactive|ايجابي|إيجابي|سلبي|موجب|سالب|تفاعلي",RegexOptions.IgnoreCase)){
      rows.Add(new(Get(name),v,Get(unit),Get(reference),Get(referenceUnit),Regex.IsMatch(Get(flag),@"^(critical|panic|حرج|حرجة)$",RegexOptions.IgnoreCase)));continue;
     }
    }
   }
   // A conservative line-oriented PDF layout; never fill missing fields with generic normal ranges.
   var m=Regex.Match(LabResultValues.Digits(line),@"^(?<name>[\p{L}][\p{L}\d /()_-]{1,70}?)\s+(?<value>[<>≤≥]?\s*[+-]?\d+(?:[.,٫]\d+)?)\s+(?:[HL]\s+)?(?<unit>[^\s|,]{1,30})\s+(?<ref>(?:[<>≤≥]=?\s*)?[+-]?\d+(?:[.,٫]\d+)?(?:\s*[-–]\s*[+-]?\d+(?:[.,٫]\d+)?)?)\s*(?<flag>H|L|HIGH|LOW|critical|panic|حرج)?$",RegexOptions.IgnoreCase);
   if(m.Success){rows.Add(new(m.Groups["name"].Value,m.Groups["value"].Value,m.Groups["unit"].Value,m.Groups["ref"].Value,null,Regex.IsMatch(m.Groups["flag"].Value,@"critical|panic|حرج",RegexOptions.IgnoreCase)));continue;}
   missed++;
   if(rows.Count>80)break;
  }
  if(rows.Count>80)throw new ArgumentException("Split reports into at most 80 rows.");
  return new(rows.ToArray(),new[]{"Review every extracted row against the original report before interpretation. Unreadable scans, multi-column layouts and patient-specific reference groups require manual correction.","راجع كل صف مقابل التقرير الأصلي قبل التفسير. الصور غير المقروءة والجداول المعقدة والمراجع المتعددة تحتاج تصحيحًا يدويًا."},missed);
 }
 const string Num=@"[+-]?\d+(?:[.,٫]\d+)?";
 const string Ref=@"(?:[<>≤≥]=?\s*)?"+Num+@"(?:\s*[-–]\s*"+Num+@")?";
 static List<LabValueInput> Blocks(string text){
  var rows=new List<LabValueInput>();
  var lines=LabResultValues.Digits(text).Replace("\r","").Split('\n');
  bool hasReference=Regex.IsMatch(text,@"Normal\s*Range\s*:|Reference\s*(?:Range|Interval)\s*:|المجال المرجعي\s*:",RegexOptions.IgnoreCase);
  if(!hasReference)return rows;
  LabValueInput? pending=null;string wrapped="";
  void Flush(){if(pending!=null){rows.Add(pending);pending=null;}wrapped="";}
  foreach(var raw in lines){
   var line=raw.Trim();if(line.Length==0)continue;
   if(Regex.IsMatch(line,@"^(Printed|Approved|Lab Director|Patient|Sample No|Consultant|Age\s*:|Sex\s*:|Transaction|Number of Tests|Test Name|Page \d)",RegexOptions.IgnoreCase)){if(Regex.IsMatch(line,@"^(Printed|Page \d)",RegexOptions.IgnoreCase))Flush();continue;}
   if(pending!=null&&Regex.IsMatch(line,@"^(?:Flag\s*:\s*)?(critical|panic|حرج|حرجة)$",RegexOptions.IgnoreCase)){pending=pending with{Critical=true};continue;}
   var range=Regex.Match(line,@"(?:Normal\s*Range|Reference\s*(?:Range|Interval)|المجال المرجعي)\s*:\s*(?<rest>.*)",RegexOptions.IgnoreCase);
   if(range.Success&&pending!=null){
    string rest=range.Groups["rest"].Value;var m=Regex.Match(rest,Ref);
    if(m.Success)pending=pending with{Reference=m.Value.Trim(),ReferenceNotes=Regex.Replace(rest,@"\s{2,}.*$","").Trim()};
    // Record the complete category label and primary-column number, not the parallel SI number.
    if(m.Success){var label=rest[..m.Index].Trim();if(Regex.IsMatch(label,@"\b(male|female|child|adult|pregnan|neonat)|ذكر|أنثى|طفل|حامل",RegexOptions.IgnoreCase))pending=pending with{Reference=""};pending=pending with{ReferenceNotes=(label.Length>0?label+": ":"")+m.Value.Trim()};}
    continue;
   }
   var value=Regex.Match(line,@"^(?<name>[\p{L}][\p{L}\d ,()/_.+-]*?)\s+(?<value>[<>≤≥]?\s*"+Num+@")\s+(?<unit>%|[munpfkMµμ]?g\s*/\s*[dmµu]?L|mmol/[lL]|[uµμ]mol/[lL]|[munpfkMµμ]?IU/[lL]|[munpfkMµμ]?U/[lL]|fL|pg|(?:10\^[369]|10[³⁶⁹])/[uµμlL]+|ratio)(?=\s|$)",RegexOptions.IgnoreCase);
   // A wrapped test name may be followed by "level 5.1 %", or just by its value.
   if(!value.Success&&wrapped.Length>0)value=Regex.Match(wrapped+" "+line,@"^(?<name>[\p{L}][\p{L}\d ,()/_.+-]*?)\s+(?<value>[<>≤≥]?\s*"+Num+@")\s+(?<unit>%|[munpfkMµμ]?g/[dmµu]?L|mmol/[lL]|[uµμ]mol/[lL]|fL|pg|ratio)(?=\s|$)",RegexOptions.IgnoreCase);
   if(value.Success){
    string prefix=wrapped;Flush();string name=value.Groups["name"].Value.Trim();
    if(name.Equals("level",StringComparison.OrdinalIgnoreCase)&&prefix.Length>0)name=prefix+" level";
    pending=new(name.Replace(",",""),value.Groups["value"].Value,value.Groups["unit"].Value,"",null,Regex.IsMatch(line,@"\b(critical|panic)\b|حرج",RegexOptions.IgnoreCase));
    continue;
   }
   if(pending!=null&&(pending.Reference.Length>0||!string.IsNullOrEmpty(pending.ReferenceNotes))){
    // Category rows stay as annotation, never silently replace a selected target.
    var cat=Regex.Match(line,@"^(?<label>[\p{L}][\p{L} /-]{1,40}?)\s+(?<ref>"+Ref+@")");
    if(cat.Success){if(Regex.IsMatch(cat.Groups["label"].Value,@"\b(male|female|child|adult|pregnan|neonat)|ذكر|أنثى|طفل|حامل",RegexOptions.IgnoreCase))pending=pending with{Reference=""};pending=pending with{ReferenceNotes=((pending.ReferenceNotes??"")+"; "+cat.Groups["label"].Value.Trim()+": "+cat.Groups["ref"].Value.Trim())};continue;}
   }
   if(Regex.IsMatch(line,@"^[\p{L}][\p{L}\d ,()/_.+-]{2,100}$")&&!Regex.IsMatch(line,@"^(L\s+H|Normal|Prediabetic|Diabetic|Borderline|High|Low|Poor|Optimum)\b",RegexOptions.IgnoreCase)){
    wrapped=line;
   }
  }Flush();
  if(rows.Count>80)throw new ArgumentException("Split reports into at most 80 rows.");
  return rows;
 }

}
