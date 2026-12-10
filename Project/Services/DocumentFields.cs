using System.Text.RegularExpressions;
namespace LabMind;
// Deterministic fields from an explicitly selected, authorized document.
// This route reads actual source fields; it does not substitute a low similarity match.
public static class DocumentFields{
 public static bool Supported(string q)=>QuestionProfile.Read(q).Aspect is "owner" or "date" or "interval" or "identifier" or "location" or "restriction";
 public static string? Extract(string text,string q,bool includeProse=false){
  var prose=includeProse?DocumentFacts.Find(text,q):null;if(prose!=null)return prose.Text;
  var profile=QuestionProfile.Read(q);string label=profile.Aspect switch{
   "owner"=>@"project coordinator|project owner|owner|contact|coordinator|responsible|منسق المشروع|منسق|مسؤول المشروع|المسؤول|صاحب",
   "date"=>@"review date|date|deadline|scheduled date|تاريخ المراجعة|تاريخ|موعد",
   "interval"=>@"review interval|interval|frequency|فترة المراجعة|فترة|تكرار",
   "identifier"=>@"inventory code|verification marker|code|identifier|رمز المخزون|رمز|كود|معرف",
   "location"=>@"storage location|location|موقع التخزين|موقع|مكان",
   "restriction"=>@"restriction|instructions|تعليمات",_=>"(?!)"
  };
  var table=profile.Table(text);if(table!=null)return table;
  var field=Regex.Match(text,@"(?:^|[.!؟\n])\s*(?<label>"+label+@")\s*:\s*(?<value>[^.\r\n]{1,180})",RegexOptions.IgnoreCase);
  if(field.Success)return field.Groups["label"].Value+": "+field.Groups["value"].Value.Trim()+".";
  var lines=QuestionProfile.Sentences(text);
  string pattern=profile.Aspect switch{
   "interval"=>@"\bevery\s+\d+\s+(days?|weeks?|months?|years?)\b|كل\s+\d+\s*(يوما|يوم|أيام|اسبوع|أسبوع|شهر|سنة)",
   "restriction"=>@"\b(?:never|must not|do not|should not)\b|ممنوع|لا يجب",
   _=>"(?!)"
  };
  return lines.FirstOrDefault(s=>Regex.IsMatch(s,pattern,RegexOptions.IgnoreCase));
 }
}
