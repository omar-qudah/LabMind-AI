using Microsoft.AspNetCore.Mvc;using Microsoft.AspNetCore.Authorization;using Microsoft.EntityFrameworkCore;using Microsoft.AspNetCore.Identity;using System.Security.Claims;using System.Text.Json;
namespace LabMind;
[ApiController,Route("api")]
public class AdminController(LabDb db,WorkerClient worker,IHttpClientFactory clients,IConfiguration config,UserManager<User> identity):ControllerBase{
 [HttpGet("health")]public async Task<object> Health(){bool sql=await db.Database.CanConnectAsync();bool ai=false,embedding=false;try{await worker.Health();embedding=true;}catch{}try{var r=await clients.CreateClient("llm").GetAsync("/health");ai=r.IsSuccessStatusCode;}catch{}return new{sql,embedding,llm=ai,ready=sql&&embedding&&ai,model=config["ModelName"],version="LabMind 3.1"};}
 [Authorize(Roles="Admin"),HttpGet("admin/metrics")]public async Task<object> Metrics(){JsonElement? service=null;try{service=await worker.Health();}catch{}
 return new{documents=await db.Documents.CountAsync(x=>!x.Deleted),indexed=await db.Documents.CountAsync(x=>!x.Deleted&&x.Status=="Ready"),pages=await db.Documents.Where(x=>!x.Deleted).SumAsync(x=>x.PageCount),chunks=await db.DocumentChunks.CountAsync(x=>!x.Document.Deleted),sources=await db.DocumentSources.CountAsync(),uploads=await db.UploadedFiles.CountAsync(x=>!x.Document.Deleted),conversations=await db.ChatSessions.CountAsync(),unanswered=await db.UnansweredQuestions.CountAsync(),feedback=await db.UserFeedback.CountAsync(),averageResponseMs=await db.ChatMessages.Where(x=>x.Role=="assistant").Select(x=>(double?)x.ElapsedMs).AverageAsync(),jobs=await db.IndexingJobs.Where(x=>x.Document.IsKnowledgeBase).OrderByDescending(x=>x.Id).Take(30).Select(x=>new{x.Id,x.DocumentId,title=x.Document.Title,x.Status,x.Error,x.Created,x.Finished}).ToListAsync(),categories=await db.DocumentCategories.Select(x=>new{x.Id,x.Name,count=db.Documents.Count(d=>d.CategoryId==x.Id&&!d.Deleted)}).ToListAsync(),service,model=config["ModelName"],contextTokens=config.GetValue<int>("ModelContextTokens",3072)};
 }
 [Authorize(Roles="Admin"),HttpGet("admin/review")]public object Review()=>new{message="Use /api/manage/feedback for privacy-preserving quality review."};
 [Authorize(Roles="Admin"),HttpGet("admin/users")]public async Task<object> Users()=>await db.Users.Select(x=>new{x.Id,x.Name,role=x.Role.Name,x.Enabled}).ToListAsync();
 public record CreateUser(string Name,string Password,string Role="User");
 [Authorize(Roles="Admin"),HttpPost("admin/users")]public async Task<IActionResult> AddUser(CreateUser req){if(req.Password.Length<12||!System.Text.RegularExpressions.Regex.IsMatch(req.Name,@"^[a-zA-Z0-9_.-]{3,60}$"))return BadRequest(new{error="Use a valid username and a password of 12+ characters."});var name=req.Name.ToLowerInvariant();if(await db.Users.AnyAsync(x=>x.Name==name))return Conflict();var role=await db.Roles.FirstOrDefaultAsync(x=>x.Name==req.Role);if(role==null)return BadRequest();var u=new User{Name=name,RoleId=role.Id,Created=DateTime.UtcNow};var result=await identity.CreateAsync(u,req.Password);if(!result.Succeeded)return BadRequest(new{error=string.Join(" ",result.Errors.Select(x=>x.Description))});db.AuditLogs.Add(new AuditLog{UserId=int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!),Action="User created",Detail=u.Id.ToString()});await db.SaveChangesAsync();return Ok(new{u.Id,u.Name});}
 public record UserAccess(bool Enabled,string Role);
 [Authorize(Roles="Admin"),HttpPatch("admin/users/{id:int}")]public IActionResult Access(int id,UserAccess req)=>StatusCode(410,new{error="Use /api/manage/users/{id} for transactional account changes."});
 public record CategoryName(string Name);
 [Authorize(Roles="Admin"),HttpPost("admin/categories")]public async Task<IActionResult> Category(CategoryName req){if(req.Name.Trim().Length is <2 or >80)return BadRequest();var c=new DocumentCategory{Name=req.Name.Trim()};db.DocumentCategories.Add(c);await db.SaveChangesAsync();return Ok(c);}

 [Authorize(Roles="Admin"),HttpGet("admin/settings")]public async Task<object> Settings()=>await db.ApplicationSettings.ToListAsync();
 public record SettingChange(string Key,string Value);
 [Authorize(Roles="Admin"),HttpPut("admin/settings")]public async Task<IActionResult> SettingsUpdate(SettingChange req){
 bool valid=req.Key=="Retrieval.TopK"?int.TryParse(req.Value,out var k)&&k>=1&&k<=3:req.Key=="Retrieval.MinimumScore"&&double.TryParse(req.Value,System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out var s)&&s>=.75&&s<=.95;
 if(!valid)return BadRequest(new{error="TopK must be 1–3; MinimumScore must be 0.75–0.95."});
 var setting=await db.ApplicationSettings.SingleOrDefaultAsync(x=>x.Key==req.Key);if(setting==null)return NotFound();setting.Value=req.Value;db.AuditLogs.Add(new AuditLog{UserId=int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!),Action="Update setting",Detail=req.Key+"="+req.Value});await db.SaveChangesAsync();return Ok();
 }
}
