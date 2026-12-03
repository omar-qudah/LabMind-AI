using Microsoft.AspNetCore.Mvc;using Microsoft.AspNetCore.Authorization;using Microsoft.EntityFrameworkCore;using System.Security.Claims;using System.Security.Cryptography;using System.Text.Json;
namespace LabMind;
[Authorize,ApiController,Route("api/documents")]
public class DocumentsController(LabDb db,WorkerClient worker,DocumentRepository repository):ControllerBase{
 int Uid=>int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);bool Admin=>User.IsInRole("Admin");
 IQueryable<Document> Accessible()=>repository.Authorized(Uid);
 async Task Queue(Document d){if(!await db.IndexingJobs.AnyAsync(x=>x.DocumentId==d.Id&&(x.Status=="Running"||x.Status=="Pending"))){d.Status="Pending";db.IndexingJobs.Add(new IndexingJob{DocumentId=d.Id});await db.SaveChangesAsync();}}
 [HttpGet]public async Task<object> List()=>await Accessible().OrderByDescending(x=>x.Id).Select(x=>new{x.Id,x.Title,x.IsKnowledgeBase,x.OwnerId,x.CategoryId,category=x.Category.Name,x.Status,x.Error,x.Language,x.PageCount,x.Bytes,chunks=x.Chunks.Count,source=x.Source!=null?x.Source.Url:"",license=x.Source!=null?x.Source.License:"User supplied",x.PublicationDate,x.Version}).ToListAsync();
 [HttpGet("/api/categories")]public async Task<object> Categories()=>await db.DocumentCategories.OrderBy(x=>x.Id).ToListAsync();
 [HttpPost("upload"),RequestSizeLimit(60*1024*1024)]public async Task<IActionResult> Upload([FromForm]List<IFormFile> files,[FromForm]bool knowledgeBase=false,[FromForm]int? categoryId=null,[FromForm]string? sourceUrl=null,[FromForm]string? license=null){
 if(knowledgeBase&&!Admin)return Forbid();if(files.Count<1||files.Count>10)return BadRequest(new{error="Choose 1–10 files."});
 int category=categoryId??(await db.DocumentCategories.SingleAsync(x=>x.Name=="My documents")).Id;
 if(!await db.DocumentCategories.AnyAsync(x=>x.Id==category))return BadRequest();
 if(knowledgeBase&&(string.IsNullOrWhiteSpace(license)||!Uri.TryCreate(sourceUrl,UriKind.Absolute,out var uri)||uri.Scheme!="https"))return BadRequest(new{error="Knowledge base uploads require an HTTPS source URL and usage license."});
 var result=new List<object>();
 foreach(var f in files){
 var name=System.IO.Path.GetFileName(f.FileName);var ext=System.IO.Path.GetExtension(name).ToLowerInvariant();
 if(name.Length>200)return BadRequest(new{error="Filename exceeds 200 characters."});
 if(!new[]{".pdf",".docx",".txt",".md",".html",".htm",".csv",".xlsx"}.Contains(ext)||f.Length<=0||f.Length>30*1024*1024)return BadRequest(new{error="Unsupported file type, empty file, or file larger than 30MB."});
 var dir=$@"D:\LabMind\Uploads\{Uid}";Directory.CreateDirectory(dir);var path=System.IO.Path.Combine(dir,Guid.NewGuid()+ext);
 using(var output=System.IO.File.Create(path)){await f.CopyToAsync(output);}
 var hash=Convert.ToHexString(SHA256.HashData(await System.IO.File.ReadAllBytesAsync(path)));
 var old=await db.Documents.FirstOrDefaultAsync(x=>!x.Deleted&&x.Hash==hash&&x.OwnerId==Uid&&x.IsKnowledgeBase==knowledgeBase);
 if(old!=null){System.IO.File.Delete(path);result.Add(new{id=old.Id,duplicate=true});continue;}
 // Validate signatures, expansion limits and extractability before queueing vectors.
 try{await worker.SerializedPost("/extract",new{path});}catch{System.IO.File.Delete(path);return BadRequest(new{error="The file could not be validated or contains no extractable text. Scanned PDFs require a text layer."});}
 DocumentSource? source=null;if(knowledgeBase){source=new DocumentSource{Organization="Administrator supplied",Url=sourceUrl!,License=license!};db.DocumentSources.Add(source);}
 var d=new Document{Title=name,Path=path,Hash=hash,OwnerId=Uid,IsKnowledgeBase=knowledgeBase,CategoryId=category,Bytes=f.Length,Source=source};
 db.Documents.Add(d);await db.SaveChangesAsync();db.UploadedFiles.Add(new UploadedFile{DocumentId=d.Id,UserId=Uid,OriginalName=name});db.AuditLogs.Add(new AuditLog{UserId=Uid,Action="Upload",Detail=$"Document {d.Id}"});await Queue(d);result.Add(new{id=d.Id,duplicate=false});
 }return Ok(result);
 }
 [HttpGet("{id:int}/content")]public async Task<IActionResult> Content(int id){var d=await Accessible().FirstOrDefaultAsync(x=>x.Id==id);if(d==null)return NotFound();var chunks=await db.DocumentChunks.Where(x=>x.DocumentId==id).OrderBy(x=>x.Ordinal).Select(x=>new{x.Text,x.Page,x.Section}).ToListAsync();return Ok(new{d.Title,chunks});}
 [HttpDelete("{id:int}")]public async Task<IActionResult> Delete(int id){var d=await db.Documents.FirstOrDefaultAsync(x=>x.Id==id&&!x.Deleted);if(d==null||(!Admin&&(d.OwnerId!=Uid||d.IsKnowledgeBase)))return NotFound();d.Deleted=true;d.Status="Deleted";await db.SaveChangesAsync();await worker.Post("/delete",new{documentId=id});if(System.IO.File.Exists(d.Path))System.IO.File.Delete(d.Path);var extracted=$@"D:\LabMind\Documents\Extracted\{id}.json";if(System.IO.File.Exists(extracted))System.IO.File.Delete(extracted);db.AuditLogs.Add(new AuditLog{UserId=Uid,Action="Delete document",Detail=id.ToString()});await db.SaveChangesAsync();return Ok();}
 [HttpPost("{id:int}/reindex")]public async Task<IActionResult> Reindex(int id){var d=await Accessible().FirstOrDefaultAsync(x=>x.Id==id);if(d==null||(!Admin&&(d.OwnerId!=Uid||d.IsKnowledgeBase)))return NotFound();await Queue(d);return Ok();}
 [Authorize(Roles="Admin"),HttpPost("import")]public async Task<object> Import(){
 var path=@"D:\LabMind\Documents\source-manifest.json";if(!System.IO.File.Exists(path))throw new ArgumentException("Download the source manifest first.");
 var records=JsonSerializer.Deserialize<List<ImportRecord>>(await System.IO.File.ReadAllTextAsync(path),new JsonSerializerOptions{PropertyNameCaseInsensitive=true})!;
 int added=0,duplicates=0;
 foreach(var r in records.Where(x=>x.Status=="downloaded"&&x.Eligible)){
 var full=System.IO.Path.GetFullPath(r.Path);if(!full.StartsWith(@"D:\LabMind\Documents\Originals\",StringComparison.OrdinalIgnoreCase))continue;
 if(!System.IO.File.Exists(full))continue;
 var hash=Convert.ToHexString(SHA256.HashData(await System.IO.File.ReadAllBytesAsync(full)));
 if(await db.Documents.AnyAsync(x=>!x.Deleted&&x.IsKnowledgeBase&&x.Hash==hash)){duplicates++;continue;}
 var cat=await db.DocumentCategories.FirstOrDefaultAsync(x=>x.Name==r.Category)??await db.DocumentCategories.FirstAsync();
 var src=new DocumentSource{Organization=r.Organization,Url=r.Url,License=r.License,LicenseUrl=r.LicenseUrl};db.DocumentSources.Add(src);
 var d=new Document{Title=r.Title,Path=full,Hash=hash,IsKnowledgeBase=true,CategoryId=cat.Id,Source=src,Bytes=new FileInfo(full).Length,Version=r.Version,PublicationDate=r.PublicationDate};db.Documents.Add(d);await db.SaveChangesAsync();await Queue(d);added++;
 }return new{added,duplicates};
 }
 public record ImportRecord(string Title,string Path,string Url,string Organization,string License,string LicenseUrl,string Category,string Status,string Version="",string PublicationDate="",bool Eligible=true);
}
