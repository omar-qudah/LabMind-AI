using System.Text.RegularExpressions;using System.Globalization;
namespace LabMind;
public static class EvidenceRules{
 static readonly Dictionary<string,string> MedicalTerms=System.Text.Json.JsonSerializer.Deserialize<Dictionary<string,string>>(File.ReadAllText(Path.Combine(AppContext.BaseDirectory,"medical-terminology.json")))!;
 public static string? UnsupportedMedicalConcept(string answer,string evidence){
 bool Contains(string text,string term){
  var pattern=Regex.Escape(term.TrimEnd('s'));if(term.StartsWith("antibod",StringComparison.OrdinalIgnoreCase))pattern="antibod(?:y|ies)";
  return Regex.IsMatch(text,@"(?<![A-Za-z])"+pattern+@"s?(?![A-Za-z])",RegexOptions.IgnoreCase);
 }
 foreach(var pair in MedicalTerms.OrderByDescending(x=>x.Key.Length)){
  bool arabic=Regex.IsMatch(answer,@"[\u0600-\u06ff]")&&answer.Contains(pair.Value,StringComparison.OrdinalIgnoreCase);
  if((Contains(answer,pair.Key)||arabic)&&!Contains(evidence,pair.Key)){
   // English aliases with the same vetted Arabic label are interchangeable evidence names.
   if(!MedicalTerms.Any(other=>other.Value==pair.Value&&Contains(evidence,other.Key)))return pair.Key;
  }
 }
 return null;
 }
 // Numeric notation can change between languages without changing the quantity.
 static readonly Dictionary<string,string> NumberWords=new(StringComparer.OrdinalIgnoreCase){
 ["zero"]="0",["one"]="1",["two"]="2",["three"]="3",["four"]="4",["five"]="5",["six"]="6",["seven"]="7",["eight"]="8",["nine"]="9",["ten"]="10",["eleven"]="11",["twelve"]="12",["thirteen"]="13",["fourteen"]="14",["fifteen"]="15",["sixteen"]="16",["seventeen"]="17",["eighteen"]="18",["nineteen"]="19",["twenty"]="20",
 ["صفر"]="0",["واحد"]="1",["اثنين"]="2",["اثنان"]="2",["ثلاثة"]="3",["ثلاث"]="3",["أربعة"]="4",["أربع"]="4",["خمسة"]="5",["خمس"]="5",["ستة"]="6",["ست"]="6",["سبعة"]="7",["سبع"]="7",["ثمانية"]="8",["ثمان"]="8",["تسعة"]="9",["تسع"]="9",["عشرة"]="10",["عشر"]="10"};
 public static HashSet<string> Numbers(string text){
 text=Regex.Replace(text,@"\[\d+\]","");
 text=Regex.Replace(text,@"\b[\p{L}]+\b",m=>NumberWords.GetValueOrDefault(m.Value,m.Value));
 text=new string(text.Select(c=>char.IsDigit(c)?(char)('0'+(int)char.GetNumericValue(c)):c).ToArray());
 return Regex.Matches(text,@"\d+(?:[.,]\d+)?").Select(m=>m.Value.Replace(",","")).ToHashSet();
 }
}
