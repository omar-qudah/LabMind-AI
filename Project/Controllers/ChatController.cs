using Microsoft.AspNetCore.Mvc;using Microsoft.AspNetCore.Authorization;using Microsoft.EntityFrameworkCore;using System.Security.Claims;
namespace LabMind;
[Authorize,ApiController,Route("api")]
public class ChatController(LabDb db,RagService rag):ControllerBase{
 int Uid=>int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
 [HttpGet("sessions")]public async Task<object> Sessions()=>await db.ChatSessions.Where(x=>x.UserId==Uid).OrderByDescending(x=>x.Id).Select(x=>new{x.Id,x.Title,x.Created}).ToListAsync();
 [HttpGet("sessions/{id:int}")]public async Task<IActionResult> History(int id){if(!await db.ChatSessions.AnyAsync(x=>x.Id==id&&x.UserId==Uid))return NotFound();return Ok(await db.ChatMessages.Where(x=>x.ChatSessionId==id).OrderBy(x=>x.Id).Select(x=>new{x.Id,x.Role,x.Content,x.ElapsedMs,x.Mode,x.Insufficient,sources=x.Sources.Where(s=>!s.DocumentChunk.Document.Deleted&&(s.DocumentChunk.Document.IsKnowledgeBase||s.DocumentChunk.Document.OwnerId==Uid)).Select(s=>new{number=s.CitationNumber,documentId=s.DocumentChunk.DocumentId,title=s.DocumentChunk.Document.Title,organization=s.DocumentChunk.Document.Source!=null?s.DocumentChunk.Document.Source.Organization:"User document",url=s.DocumentChunk.Document.Source!=null?s.DocumentChunk.Document.Source.Url:"",page=s.DocumentChunk.Page,section=s.DocumentChunk.Section,passage=s.DocumentChunk.Text,score=s.Score})}).ToListAsync());}
 public record Rename(string Title);
 [HttpPatch("sessions/{id:int}")]public async Task<IActionResult> RenameSession(int id,Rename req){var s=await db.ChatSessions.FirstOrDefaultAsync(x=>x.Id==id&&x.UserId==Uid);if(s==null)return NotFound();s.Title=req.Title.Trim()[..Math.Min(req.Title.Trim().Length,100)];await db.SaveChangesAsync();return Ok();}
 [HttpDelete("sessions/{id:int}")]public async Task<IActionResult> Delete(int id){var s=await db.ChatSessions.FirstOrDefaultAsync(x=>x.Id==id&&x.UserId==Uid);if(s==null)return NotFound();db.ChatSessions.Remove(s);await db.SaveChangesAsync();return Ok();}
 [HttpPost("chat")]public async Task<object> Ask(AskRequest req,CancellationToken ct)=>await rag.Ask(Uid,req,ct);
 public record Feedback(int MessageId,int Rating,string Comment);
 [HttpPost("feedback")]public async Task<IActionResult> FeedbackPost(Feedback f){if(f.Rating is not (-1 or 1)||!await db.ChatMessages.AnyAsync(x=>x.Id==f.MessageId&&x.ChatSession.UserId==Uid))return BadRequest();db.UserFeedback.Add(new UserFeedback{UserId=Uid,ChatMessageId=f.MessageId,Rating=f.Rating,Comment=f.Comment[..Math.Min(f.Comment.Length,1000)]});await db.SaveChangesAsync();return Ok();}
}
