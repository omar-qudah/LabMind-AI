using Microsoft.AspNetCore.Authorization;using Microsoft.AspNetCore.Mvc;using Microsoft.EntityFrameworkCore;using System.Security.Claims;
namespace LabMind;
[Authorize,ApiController,Route("api/documents")]
public class DocumentMetadataController(LabDb db,WorkerClient worker):ControllerBase{
 public record Edit(string Title,int CategoryId,string? Organization=null,string? SourceUrl=null,string? License=null);
 [HttpPatch("{id:int}/metadata")]public async Task<IActionResult> Update(int id,Edit req){
 int uid=int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
 var d=await db.Documents.FirstOrDefaultAsync(x=>x.Id==id&&!x.Deleted);
 if(d==null||(!User.IsInRole("Admin")&&(d.OwnerId!=uid||d.IsKnowledgeBase)))return NotFound();
 if(string.IsNullOrWhiteSpace(req.Title)||req.Title.Length>300||!await db.DocumentCategories.AnyAsync(x=>x.Id==req.CategoryId))return BadRequest();
 if(User.IsInRole("Admin")&&d.IsKnowledgeBase&&req.SourceUrl!=null){if(!Uri.TryCreate(req.SourceUrl,UriKind.Absolute,out var url)||url.Scheme!="https"||req.SourceUrl.Length>1000||req.Organization?.Length>200||req.License?.Length>500)return BadRequest();await db.Entry(d).Reference(x=>x.Source).LoadAsync();if(d.Source!=null){d.Source.Url=req.SourceUrl;d.Source.Organization=req.Organization??d.Source.Organization;d.Source.License=req.License??d.Source.License;}}
 bool titleChanged=d.Title!=req.Title;d.Title=req.Title.Trim();d.CategoryId=req.CategoryId;
 if(titleChanged){d.Status="Pending";if(!await db.IndexingJobs.AnyAsync(x=>x.DocumentId==id&&(x.Status=="Pending"||x.Status=="Running")))db.IndexingJobs.Add(new IndexingJob{DocumentId=id});}
 await db.SaveChangesAsync();
 if(!titleChanged){try{await worker.Post("/metadata",new{documentId=id,categoryId=d.CategoryId});}catch{d.Status="Pending";if(!await db.IndexingJobs.AnyAsync(x=>x.DocumentId==id&&(x.Status=="Pending"||x.Status=="Running")))db.IndexingJobs.Add(new IndexingJob{DocumentId=id});await db.SaveChangesAsync();}}
 db.AuditLogs.Add(new AuditLog{UserId=uid,Action="Edit document metadata",Detail=id.ToString()});await db.SaveChangesAsync();return Ok();
 }
}
