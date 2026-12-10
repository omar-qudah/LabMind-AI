using Microsoft.EntityFrameworkCore;using System.Text.Json;using System.Diagnostics;
namespace LabMind;
public record RagOptions{
 public string AnswerStyle{get;set;}="generated";public string Mode{get;set;}="hybrid";public double KeywordWeight{get;set;}=.5;public double SemanticWeight{get;set;}=.5;public int Candidates{get;set;}=24;public int TopK{get;set;}=2;public double MinimumRelevance{get;set;}=.25;public double MinimumSemantic{get;set;}=.77;public int MaxContextTokens{get;set;}=1000;public int MaxResponseTokens{get;set;}=240;public int HistoryLength{get;set;}=1;public int TimeoutSeconds{get;set;}=180;public double Temperature{get;set;}=0;public bool Caching{get;set;}=true;public bool Streaming{get;set;}=true;
 public bool Valid()=>AnswerStyle is "evidence" or "generated"&&Mode is "hybrid" or "keyword" or "semantic"&&KeywordWeight>=0&&SemanticWeight>=0&&Math.Abs(KeywordWeight+SemanticWeight-1)<.0001&&Candidates is >=5 and <=80&&TopK is >=1 and <=3&&MinimumRelevance is >=.1 and <=.95&&MinimumSemantic is >=.75 and <=.95&&MaxContextTokens is >=400 and <=1600&&MaxResponseTokens is >=60 and <=300&&HistoryLength is >=0 and <=2&&TimeoutSeconds is >=30 and <=240&&Temperature is >=0 and <=.5;
}
public class RetrievalService(LabDb db,WorkerClient worker){
 static readonly JsonSerializerOptions json=new(){PropertyNameCaseInsensitive=true,PropertyNamingPolicy=JsonNamingPolicy.CamelCase};
 public async Task<RagOptions> Options(CancellationToken ct=default){var s=await db.ApplicationSettings.AsNoTracking().Where(x=>x.Key=="Rag.Config").Select(x=>x.Value).FirstOrDefaultAsync(ct);return s==null?new():JsonSerializer.Deserialize<RagOptions>(s,json)??new();}
 public async Task<JsonElement> Search(int uid,AskRequest r,string query,RagOptions o,bool debug,CancellationToken ct){
 var docs=db.Documents.AsNoTracking().Where(x=>!x.Deleted&&x.Active&&x.Status=="Ready"&&(x.IsKnowledgeBase||x.OwnerId==uid));
 if(debug||r.Mode=="kb")docs=docs.Where(x=>x.IsKnowledgeBase);
 if(!debug&&r.Mode=="uploads")docs=docs.Where(x=>!x.IsKnowledgeBase&&x.OwnerId==uid);
 if(!debug&&r.Mode=="all"&&System.Text.RegularExpressions.Regex.IsMatch(query,@"my (?:uploaded )?(?:file|document)|الملف المرفوع|ملفي|وثيقتي",System.Text.RegularExpressions.RegexOptions.IgnoreCase))docs=docs.Where(x=>!x.IsKnowledgeBase&&x.OwnerId==uid);
 if(r.DocumentIds?.Length>0)docs=docs.Where(x=>r.DocumentIds.Contains(x.Id));
 if(r.CategoryId.HasValue)docs=docs.Where(x=>x.CategoryId==r.CategoryId);
 var sqlWatch=Stopwatch.StartNew();var authorized=await docs.Select(x=>new{x.Id,x.Title,x.IsKnowledgeBase}).ToArrayAsync(ct);var topic=TopicOntology.Resolve(query,authorized.Select(x=>(x.Id,x.Title)));var ids=topic.DocumentIds.Length>0?topic.DocumentIds.Concat(r.Mode=="all"?authorized.Where(x=>!x.IsKnowledgeBase).Select(x=>x.Id):Array.Empty<int>()).Distinct().ToArray():authorized.Select(x=>x.Id).ToArray();
var scopeSqlMs=sqlWatch.Elapsed.TotalMilliseconds;
 var result=await worker.Post("/hybrid",new{question=topic.Query,topicAnchors=topic.Anchors,userId=uid,publicScope=r.Mode=="kb",allowedIds=ids,debug,settings=new{mode=o.Mode,keywordWeight=o.KeywordWeight,candidates=o.Candidates,caching=o.Caching}},ct);
 var node=System.Text.Json.Nodes.JsonNode.Parse(result.GetRawText())!;node["timings"]!["authorizationSqlMs"]=scopeSqlMs;node["topicRecognized"]=topic.Exact;node["explicitDocuments"]=r.DocumentIds?.Length>0;node["questionAspect"]=QuestionProfile.Read(query).Aspect;return JsonSerializer.SerializeToElement(node);
 }
}
