using Microsoft.EntityFrameworkCore;using System.Security.Cryptography;using System.Text;using System.Text.Json;
namespace LabMind;
public class IndexingService(IServiceScopeFactory scopes,WorkerClient worker,ILogger<IndexingService> log):BackgroundService{
 protected override async Task ExecuteAsync(CancellationToken ct){
 await Task.Delay(2000,ct);
 using(var s=scopes.CreateScope()){var db=s.ServiceProvider.GetRequiredService<LabDb>();foreach(var j in await db.IndexingJobs.Where(x=>x.Status=="Running").ToListAsync(ct))j.Status="Pending";await db.SaveChangesAsync(ct);}
 while(!ct.IsCancellationRequested){try{
 using var scope=scopes.CreateScope();var db=scope.ServiceProvider.GetRequiredService<LabDb>();
 var job=await db.IndexingJobs.Include(x=>x.Document).Where(x=>x.Status=="Pending").OrderBy(x=>x.Document.IsKnowledgeBase).ThenBy(x=>x.Id).FirstOrDefaultAsync(ct);
 if(job==null){await Task.Delay(1500,ct);continue;}
 var d=job.Document;if(d.Deleted){job.Status="Cancelled";await db.SaveChangesAsync(ct);continue;}
 job.Status="Running";d.Status="Extracting";d.Error="";await db.SaveChangesAsync(ct);
 try{
 var data=await worker.SerializedPost("/extract",new{path=d.Path},ct);d.Language=data.GetProperty("language").GetString()!;d.PageCount=data.GetProperty("pages").GetInt32();
 var extracted=data.GetProperty("chunks").EnumerateArray().ToArray();d.Status="Indexing";await db.SaveChangesAsync(ct);
 // Mark unavailable before deleting/rebuilding vectors. SQL authorization also checks Ready.
 await worker.SerializedPost("/delete",new{documentId=d.Id},ct);
 var old=await db.DocumentChunks.Where(x=>x.DocumentId==d.Id).ToDictionaryAsync(x=>x.Ordinal,ct);
 for(int i=0;i<extracted.Length;i++){
 var c=old.GetValueOrDefault(i);if(c==null){c=new DocumentChunk{DocumentId=d.Id,Ordinal=i,VectorId=new Guid(SHA256.HashData(Encoding.UTF8.GetBytes($"LabMind:{d.Id}:{i}"))[..16]).ToString()};db.DocumentChunks.Add(c);}
 c.Text=extracted[i].GetProperty("text").GetString()!;c.Section=extracted[i].GetProperty("section").GetString()!;c.Page=extracted[i].GetProperty("page").ValueKind==JsonValueKind.Number?extracted[i].GetProperty("page").GetInt32():null;
 }await db.SaveChangesAsync(ct);
 var chunks=await db.DocumentChunks.Where(x=>x.DocumentId==d.Id&&x.Ordinal<extracted.Length).OrderBy(x=>x.Ordinal).ToListAsync(ct);
 foreach(var batch in chunks.Chunk(2)){await worker.SerializedPost("/upsert",new{points=batch.Select(c=>new{vectorId=c.VectorId,text=d.Title+"\n"+c.Section+"\n"+c.Text,documentId=d.Id,ownerId=d.OwnerId??0,kb=d.IsKnowledgeBase,categoryId=d.CategoryId})},ct);}
 var stale=old.Values.Where(x=>x.Ordinal>=extracted.Length).ToList();foreach(var c in stale){if(!await db.MessageSources.AnyAsync(x=>x.DocumentChunkId==c.Id,ct))db.DocumentChunks.Remove(c);}
 Directory.CreateDirectory(@"D:\LabMind\Documents\Extracted");await File.WriteAllTextAsync($@"D:\LabMind\Documents\Extracted\{d.Id}.json",data.GetRawText(),ct);
 d.Status="Ready";job.Status="Completed";job.Finished=DateTime.UtcNow;db.AuditLogs.Add(new AuditLog{Action="Indexed",Detail=$"Document {d.Id}: {extracted.Length} chunks"});
 }catch(Exception ex){d.Status="Failed";d.Error=ex.Message[..Math.Min(ex.Message.Length,1500)];job.Status="Failed";job.Error=d.Error;job.Finished=DateTime.UtcNow;log.LogError("Indexing document {Id}: {Error}",d.Id,d.Error);}
 await db.SaveChangesAsync(ct);
 }catch(OperationCanceledException) when(ct.IsCancellationRequested){break;}catch(Exception ex){log.LogError(ex,"Index worker");await Task.Delay(5000,ct);}}
 }
}
