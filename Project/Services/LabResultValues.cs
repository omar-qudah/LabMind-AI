using System.Globalization;using System.Text.RegularExpressions;
namespace LabMind;
public record LabValueInput(string Name="",string Value="",string Unit="",string Reference="",string? ReferenceUnit=null,bool Critical=false,string? ReferenceNotes=null);
public record LabAnalysisRequest(LabValueInput[] Rows,bool Confirmed=false,int? Age=null,string? Sex=null,bool? Pregnant=null,string Language="ar",bool SuggestTests=false);
public record LabValueResult(string Name,string Value,string Unit,string Reference,string Status,string Reason,string Key,bool Critical,string? ReferenceUnit=null,string? ReferenceNotes=null);
public record LabAdvice(string Id,string Text,string Url);
public record LabAssessment(List<LabValueResult> Results,List<LabAdvice> Relationships,List<LabAdvice> FollowUp,string[] Warnings,string[] Urgent,bool Arabic,List<LabAdvice>? Details=null);
public static class LabResultValues{
 public static string Digits(string s)=>new(s.Select(c=>char.IsDigit(c)?(char)('0'+char.GetNumericValue(c)):c).ToArray());
 public static string Norm(string s)=>QuestionProfile.Normalize(Digits(s)).Trim();
 static string Unit(string s){
  // SI prefixes are case-sensitive: mIU and MIU must never be treated as equal.
  var unit=Regex.Replace(s.Replace("10⁹","10^9").Replace("10³","10^3").Replace("µ","u").Replace("μ","u").Replace("×","x").Normalize(System.Text.NormalizationForm.FormKC),@"\s+","");
  return Regex.Replace(unit,@"/(?<prefix>[pnufmdcM]?)l(?=$|[^\p{L}])",m=>"/"+m.Groups["prefix"].Value+"L");
 }
 const string Numeric=@"[+-]?(?:\d+(?:[.,٫]\d*)?|[.,٫]\d+)(?:[eE][+-]?\d{1,2})?";
 record Bound(decimal V,bool Inclusive);
 record Interval(Bound Low,Bound High);
 static bool Number(string raw,out decimal v){
  raw=Digits(raw).Trim().Replace('٫','.').Replace('−','-');v=0;
  if(Regex.IsMatch(raw,@"^\d{1,3},\d{3}$"))return false;
  if(raw.Count(c=>c==',')==1&&!raw.Contains('.'))raw=raw.Replace(',','.');
  return Regex.IsMatch(raw,@"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d{1,2})?$")&&decimal.TryParse(raw,NumberStyles.Float,CultureInfo.InvariantCulture,out v);
 }
 static Interval? Parse(string raw){
  raw=Digits(raw).Trim().Replace('−','-').Replace('–','-').Replace('—','-').Replace("≤","<=").Replace("≥",">=");
  var pair=Regex.Match(raw,@"^(?<a>"+Numeric+@")\s*(?:-|to|إلى|الى)\s*(?<b>"+Numeric+@")$",RegexOptions.IgnoreCase);
  if(pair.Success&&Number(pair.Groups["a"].Value,out var lo)&&Number(pair.Groups["b"].Value,out var hi)&&lo<=hi)return new(new(lo,true),new(hi,true));
  var m=Regex.Match(raw,@"^(?<op><=|>=|<|>|=)?\s*(?<v>"+Numeric+@")$");
  if(!m.Success||!Number(m.Groups["v"].Value,out var v))return null;
  return m.Groups["op"].Value switch{
   "<"=>new(new(decimal.MinValue,false),new(v,false)),"<="=>new(new(decimal.MinValue,false),new(v,true)),
   ">"=>new(new(v,false),new(decimal.MaxValue,false)),">="=>new(new(v,true),new(decimal.MaxValue,false)),_=>new(new(v,true),new(v,true))
  };
 }
 static string Category(string s)=>Norm(s) switch{"negative" or "neg" or "سلبي" or "سالب"=>"negative","positive" or "pos" or "ايجابي" or "موجب"=>"positive","nonreactive" or "non reactive" or "non-reactive" or "غير تفاعلي"=>"nonreactive","reactive" or "تفاعلي"=>"reactive",_=>""};
 public static (string Status,string Reason) Classify(LabValueInput x,bool confirmed,bool ar){
  if(!confirmed)return ("unassessed",ar?"أكد القيم والوحدات وأن مرجع التقرير ينطبق على الشخص.":"Confirm values, units and that the report reference applies to this person.");
  if(string.IsNullOrWhiteSpace(x.Reference))return ("unassessed",ar?"المرجع ناقص؛ لم أستبدله بمجال عام.":"Missing report reference; no generic range was substituted.");
  var c=Category(x.Value);var expected=Category(x.Reference);
  if(c!=""&&expected!="")return (c==expected?"within":"outside",ar?"مقارنة نوعية مع المرجع، وليست تشخيصًا.":"Qualitative reference comparison, not a diagnosis.");
  if(string.IsNullOrWhiteSpace(x.Unit))return ("unassessed",ar?"الوحدة ناقصة؛ اكتب ratio للقيمة دون وحدة.":"Missing unit; use ratio for dimensionless values.");
  if(!string.IsNullOrWhiteSpace(x.ReferenceUnit)&&Unit(x.Unit)!=Unit(x.ReferenceUnit))return ("unassessed",ar?"الوحدات مختلفة؛ لا يوجد تحويل افتراضي.":"Different result/reference units; no implicit conversion.");
  var v=Parse(x.Value);var r=Parse(x.Reference);
  if(v==null||r==null)return ("unassessed",ar?"قيمة أو مرجع غير واضح أو متعدد الفئات؛ راجعه.":"Invalid/ambiguous value or multiple reference groups; review.");
  bool below=v.High.V<r.Low.V||(v.High.V==r.Low.V&&(!v.High.Inclusive||!r.Low.Inclusive));
  bool above=v.Low.V>r.High.V||(v.Low.V==r.High.V&&(!v.Low.Inclusive||!r.High.Inclusive));
  bool inside=(v.Low.V>r.Low.V||(v.Low.V==r.Low.V&&(!v.Low.Inclusive||r.Low.Inclusive)))&&(v.High.V<r.High.V||(v.High.V==r.High.V&&(!v.High.Inclusive||r.High.Inclusive)));
  return (below?"low":above?"high":inside?"within":"indeterminate",ar?"مقارنة حسابية بمرجع التقرير المؤكد؛ القيم المقيدة قد تبقى غير محسومة.":"Arithmetic comparison with the confirmed report reference; censored values may be indeterminate.");
 }
}
