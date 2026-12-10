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
  var rows=new List<LabValueInput>();int missed=0;int name=-1,result=-1,unit=-1,reference=-1,referenceUnit=-1,flag=-1;char delimiter='|';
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
}
