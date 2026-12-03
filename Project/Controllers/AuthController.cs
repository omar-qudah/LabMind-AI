using Microsoft.AspNetCore.Mvc;using Microsoft.AspNetCore.Authorization;using Microsoft.AspNetCore.Identity;using Microsoft.AspNetCore.Authentication;using Microsoft.AspNetCore.Authentication.Cookies;using System.Security.Claims;using Microsoft.EntityFrameworkCore;
namespace LabMind;
[ApiController,Route("api/auth")]
public class AuthController(LabDb db):ControllerBase{
 public record Login(string Name,string Password);
 [HttpPost("login")]public async Task<IActionResult> SignIn(Login req){
 var name=req.Name.Trim().ToLowerInvariant();var u=await db.Users.Include(x=>x.Role).SingleOrDefaultAsync(x=>x.Name==name);
 if(u==null||!u.Enabled)return Unauthorized(new{error="Invalid credentials."});
 if(u.LockedUntil>DateTime.UtcNow)return StatusCode(429,new{error="Too many attempts. Try again later."});
 if(new PasswordHasher<User>().VerifyHashedPassword(u,u.PasswordHash,req.Password)==PasswordVerificationResult.Failed){u.FailedAttempts++;if(u.FailedAttempts>=5){u.LockedUntil=DateTime.UtcNow.AddMinutes(5);u.FailedAttempts=0;}await db.SaveChangesAsync();return Unauthorized(new{error="Invalid credentials."});}
 u.FailedAttempts=0;u.LockedUntil=null;await db.SaveChangesAsync();
 var principal=new ClaimsPrincipal(new ClaimsIdentity(new[]{new Claim(ClaimTypes.NameIdentifier,u.Id.ToString()),new Claim(ClaimTypes.Name,u.Name),new Claim(ClaimTypes.Role,u.Role.Name)},CookieAuthenticationDefaults.AuthenticationScheme));
 await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme,principal);return Ok(new{id=u.Id,name=u.Name,role=u.Role.Name});
 }
 [Authorize,HttpGet("me")]public object Me()=>new{id=int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!),name=User.Identity!.Name,role=User.FindFirstValue(ClaimTypes.Role)};
 [Authorize,HttpPost("logout")]public async Task<IActionResult> Logout(){await HttpContext.SignOutAsync();return Ok();}
 public record PasswordChange(string CurrentPassword,string NewPassword);
 [Authorize,HttpPost("password")]public async Task<IActionResult> Password(PasswordChange req){if(req.NewPassword.Length<12)return BadRequest(new{error="Use at least 12 characters."});var u=await db.Users.FindAsync(int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!));var h=new PasswordHasher<User>();if(h.VerifyHashedPassword(u!,u!.PasswordHash,req.CurrentPassword)==PasswordVerificationResult.Failed)return Unauthorized();u.PasswordHash=h.HashPassword(u,req.NewPassword);await db.SaveChangesAsync();return Ok();}
}
