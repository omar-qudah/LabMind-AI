using System.Text.RegularExpressions;using System.Globalization;
namespace LabMind;
public static class EvidenceRules{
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
