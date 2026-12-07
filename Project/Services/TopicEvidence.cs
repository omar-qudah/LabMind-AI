using System.Text.Json;using System.Text.RegularExpressions;
namespace LabMind;
public static class TopicEvidence{
 static readonly HashSet<string> Stop=("what which how why when where who whose does do did is are was were be been being have has had can could should would will may might must " +
 "the a an and or of in on at for to from with about by as into than that this these those it its they their you your i my me we our " +
 "please explain tell show give write describe discuss find look check mean means used use using test tests testing blood medical laboratory lab " +
 "before after during today tomorrow yesterday time information result results ما ماذا كيف لماذا متي اين وين شو بدي مين هذا هذه ذلك الذي التي فحص تحليل اختبارات اختبار نتائج نتيجة قبل بعد خلال اليوم غدا بكرة امبارح معلومات اشرح اخبر اعطني اعمل اكتب").Split(' ').ToHashSet();
 static string Stem(string s)=>s.EndsWith("s",StringComparison.Ordinal)&&s.Length>4?s[..^1]:s;
 static string[] Words(string s)=>Regex.Matches(QuestionProfile.Normalize(s),@"[\p{L}][\p{L}-]{2,}").Select(m=>m.Value).Where(w=>!Stop.Contains(w)).Select(Stem).Distinct().Take(35).ToArray();
 // Bounded one-edit typo tolerance; no probabilistic classifier.
 static bool Near(string a,string b){
  if(a==b)return true;
  if(a.Length<6||b.Length<6||Math.Abs(a.Length-b.Length)>1)return false;
  int i=0,j=0,edits=0;
  while(i<a.Length&&j<b.Length){
   if(a[i]==b[j]){i++;j++;continue;}
   if(++edits>1)return false;
   if(a.Length>=b.Length)i++;
   if(b.Length>=a.Length)j++;
  }
  return edits+(i<a.Length||j<b.Length?1:0)<=1;
 }
 public static bool Supports(string question,DocumentChunk chunk,JsonElement anchors){
  var heading=chunk.Document.Title+" "+chunk.Section;
  if(anchors.ValueKind==JsonValueKind.Array&&anchors.GetArrayLength()>0&&EvidenceContext.SupportsAnchors(heading,anchors))return true;
  var subjects=Words(question);var titles=Words(heading);
  var shared=subjects.Where(q=>titles.Any(t=>Near(q,t))).ToArray();
  return shared.Length>=2||shared.Any(w=>w.Length>=5);
 }
}
