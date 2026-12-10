using System.Text.Json;using System.Text.RegularExpressions;
namespace LabMind;
public record TopicEntry(string Title,string[] Aliases,string ArabicLabel,string Url,string? Scope=null);
public record TopicResolution(int[] DocumentIds,string Query,object[] Anchors,bool Exact);
public static class TopicOntology{
 static readonly TopicEntry[] Entries=JsonSerializer.Deserialize<TopicEntry[]>(File.ReadAllText(Path.Combine(AppContext.BaseDirectory,"topic-ontology.json")),new JsonSerializerOptions{PropertyNameCaseInsensitive=true})!;
 static string Norm(string s){
  s=Regex.Replace(QuestionProfile.Normalize(s),@"(?<![\p{L}])(?:بال|وال|فال|كال|لل)(?=[\p{L}])","ال");
  s=Regex.Replace(s,@"(?<![\p{L}])(?:ال)+(?=[\u0621-\u064a])","");
  return Regex.Replace(s,@"[^\p{L}\d]+"," ").Trim();
 }
 static readonly HashSet<string> Generic="blood test tests testing count level levels white red complete total how prepare understand protein quality laboratory clinical cell cells in of for and the a الدم البول بروتين البروتين الخلايا فحص الفحص تحليل التحليل".Split(' ').Select(Norm).ToHashSet();
 static readonly (TopicEntry Entry,string Alias)[] Names=Entries.SelectMany(e=>e.Aliases.Select(a=>(Entry:e,Alias:Norm(a)))).Where(x=>x.Alias.Length>=2&&!Generic.Contains(x.Alias)).ToArray();
 public static string Label(string title)=>Entries.FirstOrDefault(e=>e.Title.Equals(title,StringComparison.OrdinalIgnoreCase))?.ArabicLabel??title;
 public static TopicResolution Resolve(string question,IEnumerable<(int Id,string Title)> available){
  var q=Norm(question);var found=new List<(TopicEntry e,int start,int length)>();
  var padded=" "+q+" ";
  bool testSpecific=Regex.IsMatch(q,@"\b(tests?|testing|screen|analysis|serum|urine)\b|فحص|تحليل|بول",RegexOptions.IgnoreCase);
  var eligibleNames=Names.Where(n=>n.Entry.Scope!="nutrition"||!testSpecific).ToArray();
  foreach(var name in eligibleNames){
   int position=padded.IndexOf(" "+name.Alias+" ",StringComparison.Ordinal);
   if(position>=0)found.Add((name.Entry,position,name.Alias.Length));
  }
  // Match multiword topic names across ordinary intervening question words.
  var tokens=q.Split(' ').ToHashSet();
  foreach(var name in eligibleNames){
   var parts=name.Alias.Split(' ').Where(w=>w.Length>=3&&(!Generic.Contains(w)||new[]{"blood","urine","دم","بول"}.Contains(w))&&!new[]{"ما","من","في","الدم","الفحص","فحص","تحليل","كيف","with","cope"}.Contains(w)).Distinct().ToArray();
   if(parts.Length<2||!parts.All(tokens.Contains))continue;
   var positions=parts.Select(w=>padded.IndexOf(" "+w+" ",StringComparison.Ordinal)).ToArray();
   int start=positions.Min(),end=positions.Max()+parts.OrderByDescending(w=>padded.IndexOf(" "+w+" ",StringComparison.Ordinal)).First().Length;
   found.Add((name.Entry,start,end-start));
  }
  // Longest non-overlapping names disambiguate HbA1c from hemoglobin and urine tests from blood tests.
  var spans=new List<(TopicEntry e,int start,int length)>();
  foreach(var group in found.GroupBy(x=>(x.start,x.length)).OrderByDescending(g=>g.Key.length)){
   if(spans.Any(x=>group.Key.start<x.start+x.length&&x.start<group.Key.start+group.Key.length))continue;
   var choice=group.OrderByDescending(x=>x.e.Aliases.Max(a=>Norm(a).Split(' ').Where(w=>w.Length>=3&&!Generic.Contains(w)).Count(tokens.Contains))).ThenBy(x=>x.e.Title.Length).ThenBy(x=>x.e.Title).First();
   spans.Add(choice);
  }
  bool compare=QuestionProfile.Read(question).Aspect=="comparison";
  double Specificity(TopicEntry entry){
  double score=0;
  foreach(var alias in entry.Aliases){
   var n=Norm(alias);if(!(" "+q+" ").Contains(" "+n+" ",StringComparison.Ordinal))continue;
   if(Regex.IsMatch(alias,@"^[A-Z][A-Z0-9-]{1,9}$"))score=Math.Max(score,100);
   if(Regex.IsMatch(q,@"(?:^|\s)(?:test|testing|فحص|تحليل|اختبار)\s+(?:for\s+)?"+Regex.Escape(n)+@"(?:\s|$)|(?:^|\s)"+Regex.Escape(n)+@"\s+(?:tests?|testing)(?:\s|$)",RegexOptions.IgnoreCase))score=Math.Max(score,80);
  }
  return score;
 }
 var selected=(compare?spans.OrderBy(x=>x.start):spans.OrderByDescending(x=>Specificity(x.e)).ThenByDescending(x=>x.length).ThenBy(x=>x.start)).Take(compare?2:1).Select(x=>x.e).Distinct().ToArray();
  if(selected.Length==0)return new([],question,[],false);
  var titles=selected.Select(e=>e.Title).ToHashSet(StringComparer.OrdinalIgnoreCase);
  var ids=available.Where(d=>titles.Contains(d.Title)).Select(d=>d.Id).ToArray();
  var anchors=selected.Select(e=>{
   var aliases=e.Aliases.ToList();
   var first=Regex.Match(e.Title,@"^[A-Za-z-]{5,}").Value;
   if(first.Length>0&&!Generic.Contains(first.ToLowerInvariant()))aliases.Add(first);
   return (object)new{canonical=e.Title,alternatives=aliases.Distinct(StringComparer.OrdinalIgnoreCase).ToArray()};
  }).ToArray();
  return new(ids,question+" | "+string.Join("; ",selected.Select(e=>e.Title)),anchors,true);
 }
}
