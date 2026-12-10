using System.Text.Json;using System.Text.RegularExpressions;
namespace LabMind;
public static class EvidenceSelection{
 public static int[] TrustedDocuments(JsonElement search,RagOptions options){
  if(!search.TryGetProperty("topicRecognized",out var known)||!known.GetBoolean())return [];
  search.TryGetProperty("anchors",out var anchors);
  return search.GetProperty("hits").EnumerateArray().Where(h=>EvidenceContext.Eligible(h,options,anchors)).Select(h=>h.GetProperty("documentId").GetInt32()).Distinct().ToArray();
 }
 public static List<(DocumentChunk Chunk,double Score)> Choose(JsonElement search,IReadOnlyDictionary<string,DocumentChunk> chunks,RagOptions options,string question){
  var hits=search.GetProperty("hits").EnumerateArray().ToArray();
  search.TryGetProperty("anchors",out var anchors);
  var trusted=hits.Where(h=>EvidenceContext.Eligible(h,options,anchors)&&chunks.ContainsKey(h.GetProperty("vectorId").GetString()!)).Select(h=>h.GetProperty("documentId").GetInt32()).ToHashSet();
  bool known=search.TryGetProperty("topicRecognized",out var t)&&t.GetBoolean();
  bool Eligible(JsonElement h)=>EvidenceContext.Eligible(h,options,anchors)||(known&&trusted.Contains(h.GetProperty("documentId").GetInt32())&&h.GetProperty("score").GetDouble()>=options.MinimumRelevance);
  bool scoped=search.TryGetProperty("explicitDocuments",out var explicitScope)&&explicitScope.GetBoolean();
  var profile=QuestionProfile.Read(question);
  double Section(DocumentChunk c){
   var tier=profile.Section(c.Section);
   bool introduction=Regex.IsMatch(c.Section,@"^what (is|are)|introduction|overview",RegexOptions.IgnoreCase)&&!Regex.IsMatch(c.Section,@"used for|results|risk|prepare",RegexOptions.IgnoreCase);
   int first=chunks.Values.Where(v=>v.DocumentId==c.DocumentId&&v.Section==c.Section).Min(v=>v.Ordinal);
   return tier-(introduction?Math.Min(20,c.Ordinal-first)*2:0);
  }
  var candidates=hits.Where(h=>Eligible(h)&&chunks.ContainsKey(h.GetProperty("vectorId").GetString()!)).Select(h=>(Chunk:chunks[h.GetProperty("vectorId").GetString()!],Score:h.GetProperty("score").GetDouble())).ToList();
  // A trusted exact-topic document can supply its real introductory/purpose sections.
  // Missing-vector sections have no assigned similarity; score 0 is rendered as a document excerpt.
  if(known)foreach(var c in chunks.Values.Where(c=>trusted.Contains(c.DocumentId)&&!candidates.Any(e=>e.Chunk.Id==c.Id)))candidates.Add((c,0));
  // Without a recognized topic, incidental body-text words are insufficient for shared-KB answers.
  // Require a genuine topic in the source title/section (with bounded typo tolerance).
  candidates=candidates.Where(e=>!e.Chunk.Document.IsKnowledgeBase||scoped||known||TopicEvidence.Supports(question,e.Chunk,anchors)).ToList();
  candidates=candidates.Where(e=>e.Chunk.Document.IsKnowledgeBase||profile.Aspect is "summary" or "comparison"||DocumentFields.Extract(e.Chunk.Text,question,true)!=null).ToList();
  var ordered=candidates.OrderByDescending(e=>(!e.Chunk.Document.IsKnowledgeBase||Regex.IsMatch(e.Chunk.Section,@"^Page\s+\d+$",RegexOptions.IgnoreCase))?(DocumentFacts.Find(e.Chunk.Text,question)?.Score??0)+e.Score:Section(e.Chunk)+e.Score+EvidenceContext.SentenceIntegrity(e.Chunk.Text)).ToList();
  if(profile.Aspect=="summary")return ordered.GroupBy(e=>e.Chunk.DocumentId).Select(g=>g.First()).Take(options.TopK).ToList();
  if(profile.Aspect!="comparison")return ordered.Take(options.TopK).ToList();
  var chosen=new List<(DocumentChunk Chunk,double Score)>();
  if(anchors.ValueKind==JsonValueKind.Array)foreach(var anchor in anchors.EnumerateArray().Take(2)){
   var one=JsonSerializer.SerializeToElement(new[]{anchor});
   var matches=ordered.Where(e=>EvidenceContext.SupportsAnchors(e.Chunk.Document.Title+" "+e.Chunk.Text,one)&&!chosen.Any(c=>c.Chunk.Id==e.Chunk.Id)).ToList();
   if(matches.Count>0)chosen.Add(matches[0]);
  }
  foreach(var candidate in ordered)if(chosen.Count<options.TopK&&!chosen.Any(e=>e.Chunk.Id==candidate.Chunk.Id))chosen.Add(candidate);
  return chosen.Take(options.TopK).ToList();
 }
}
