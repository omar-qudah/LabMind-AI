using Microsoft.AspNetCore.Authorization;using Microsoft.AspNetCore.Mvc;using Microsoft.EntityFrameworkCore;using System.Security.Claims;using System.Text.Json;using System.Diagnostics;
namespace LabMind;
[Authorize,ApiController,Route("api/lab-results")]
public class LabResultsController(LabDb db,GroundedComposer composer):ControllerBase{
 int Uid=>int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
 public record PreviewRequest(string? Text=null,int? DocumentId=null);
 [HttpPost("preview")]public async Task<IActionResult> Preview(PreviewRequest req,CancellationToken ct){
  string text=req.Text??"";string? title=null;
  if(req.DocumentId.HasValue){
   var doc=await db.Documents.AsNoTracking().FirstOrDefaultAsync(d=>d.Id==req.DocumentId&&d.OwnerId==Uid&&!d.IsKnowledgeBase&&!d.Deleted&&d.Active&&d.Status=="Ready",ct);
   if(doc==null)return NotFound();
   var chunks=await db.DocumentChunks.AsNoTracking().Where(c=>c.DocumentId==doc.Id).OrderBy(c=>c.Ordinal).Select(c=>c.Text).ToListAsync(ct);
   text=string.Join("\n",chunks);title=doc.Title;
  }
  if(string.IsNullOrWhiteSpace(text))return BadRequest(new{error="Paste results or choose your own Ready private report."});
  return Ok(new{preview=LabReportParser.Parse(text),title});
 }
 [HttpPost("check")]public object Check(LabAnalysisRequest req){var a=LabResultsService.Assess(req);return new{assessment=a,table=LabResultsService.Table(a)};}
 [Microsoft.AspNetCore.RateLimiting.EnableRateLimiting("chat"),HttpPost("analyze/stream")]
 public async Task Analyze(LabAnalysisRequest req,CancellationToken ct){
  var watch=Stopwatch.StartNew();var assessment=LabResultsService.Assess(req);
  Response.ContentType="text/event-stream";Response.Headers.CacheControl="no-store";Response.Headers["X-Accel-Buffering"]="no";await Response.StartAsync(ct);
  async Task Emit(string type,object data){await Response.WriteAsync("event: "+type+"\ndata: "+JsonSerializer.Serialize(data,new JsonSerializerOptions{PropertyNamingPolicy=JsonNamingPolicy.CamelCase})+"\n\n",ct);await Response.Body.FlushAsync(ct);}
  double checkedMs=watch.Elapsed.TotalMilliseconds;
  var table=LabResultsService.Table(assessment);
  await Emit("checked",new{assessment,table,checkedMs,source=LabResultsService.GeneralSource});
  if(!req.Confirmed||assessment.Results.All(r=>r.Status=="unassessed")||assessment.Urgent.Length>0){
   await Emit("done",new{modelGenerated=false,modelUsed=false,reason=assessment.Urgent.Length>0?"critical-review":"review-input",checkedMs,elapsedMs=watch.Elapsed.TotalMilliseconds});return;
  }
  await Emit("status",new{message=assessment.Arabic?"الموديل يصيغ شرحًا للحقائق المتحققة؛ الجدول أعلاه جاهز.":"The model is explaining the checked facts; the table above is ready."});
  bool locked=false;
  try{
   using var timeout=CancellationTokenSource.CreateLinkedTokenSource(ct);timeout.CancelAfter(TimeSpan.FromSeconds(120));
   await RagService.GenerationGate.WaitAsync(timeout.Token);locked=true;
   var generated=await composer.Compose(assessment.Arabic?"اشرح النتائج المعتمدة وربطها باختصار دون إضافة استنتاجات.":"Explain the approved findings and relationships without adding conclusions.",LabResultsService.Facts(assessment),assessment.Arabic,160,timeout.Token);
   await Emit("done",new{generationMode="model-ordered-evidence",modelOrganized=generated.Accepted,modelGenerated=generated.Accepted,modelUsed=generated.ModelUsed,answer=generated.Accepted?generated.Answer:"",reason=generated.Reason,checkedMs,firstTokenMs=generated.FirstTokenMs,generationMs=generated.GenerationMs,elapsedMs=watch.Elapsed.TotalMilliseconds});
  }catch(OperationCanceledException){if(!ct.IsCancellationRequested)await Emit("done",new{modelGenerated=false,modelUsed=true,reason="model-timeout",checkedMs,elapsedMs=watch.Elapsed.TotalMilliseconds});}
  catch(Exception ex) when(ex is HttpRequestException or InvalidOperationException){await Emit("done",new{modelGenerated=false,modelUsed=true,reason="model-unavailable",checkedMs,elapsedMs=watch.Elapsed.TotalMilliseconds});}
  finally{if(locked)RagService.GenerationGate.Release();}
 }
}
