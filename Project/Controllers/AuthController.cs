using Microsoft.AspNetCore.Mvc;using Microsoft.AspNetCore.Authorization;using Microsoft.AspNetCore.Identity;using Microsoft.AspNetCore.Authentication;using Microsoft.AspNetCore.Authentication.Cookies;using System.Security.Claims;using Microsoft.EntityFrameworkCore;
namespace LabMind;
[ApiController,Route("api/auth")]
public class AuthController(LabDb db,UserManager<User> users):ControllerBase{
 int Uid=>int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
 void Audit(string a,int? id=null,string outcome="Success"){db.AuditLogs.Add(new AuditLog{UserId=id,Action=a,Detail=outcome});}
 public record Login(string Name,string Password,bool RememberMe=false);
 public record Register(string Name,string Password,string FullName,string Email);
 [HttpPost("register")]public async Task<IActionResult> RegisterUser(Register r){
 if(!System.Text.RegularExpressions.Regex.IsMatch(r.Name,@"^[a-zA-Z0-9_.-]{3,60}$")||r.FullName.Length>160||r.Email.Length>254||!new System.ComponentModel.DataAnnotations.EmailAddressAttribute().IsValid(r.Email))return BadRequest(new{error="Use a valid username, name and email."});
 var name=r.Name.ToLowerInvariant();if(await db.Users.AnyAsync(x=>x.Name==name||x.Email==r.Email.ToLower()))return Conflict(new{error="Username or email unavailable."});
 var u=new User{Name=name,FullName=r.FullName.Trim(),Email=r.Email.ToLowerInvariant(),Created=DateTime.UtcNow,RoleId=(await db.Roles.SingleAsync(x=>x.Name=="User")).Id};
 var result=await users.CreateAsync(u,r.Password);if(!result.Succeeded)return BadRequest(new{error=string.Join(" ",result.Errors.Select(x=>x.Description))});
 Audit("User registration",u.Id);await db.SaveChangesAsync();return Ok(new{message="Account created. Sign in."});
 }
 [HttpPost("login")]public async Task<IActionResult> SignIn(Login req){
 var u=await db.Users.Include(x=>x.Role).SingleOrDefaultAsync(x=>x.Name==req.Name.Trim().ToLower());
 if(u==null||!u.Enabled){Audit("Login failed",u?.Id,"Invalid credentials");await db.SaveChangesAsync();return Unauthorized(new{error="Invalid credentials."});}
 if(u.LockedUntil>DateTime.UtcNow)return StatusCode(429,new{error="Too many attempts. Try later."});
 if(!await users.CheckPasswordAsync(u,req.Password)){u.FailedAttempts++;if(u.FailedAttempts>=5){u.LockedUntil=DateTime.UtcNow.AddMinutes(5);u.FailedAttempts=0;}Audit("Login failed",u.Id,"Invalid credentials");await db.SaveChangesAsync();return Unauthorized(new{error="Invalid credentials."});}
 u.FailedAttempts=0;u.LockedUntil=null;u.LastLogin=DateTime.UtcNow;
 var session=new UserSession{UserId=u.Id,Expires=DateTime.UtcNow.AddDays(req.RememberMe?14:1)};db.UserSessions.Add(session);Audit("Login success",u.Id);await db.SaveChangesAsync();
 var p=new ClaimsPrincipal(new ClaimsIdentity(new[]{new Claim(ClaimTypes.NameIdentifier,u.Id.ToString()),new Claim(ClaimTypes.Name,u.Name),new Claim(ClaimTypes.Role,u.Role.Name),new Claim("stamp",u.SecurityStamp),new Claim("session",session.Id)},CookieAuthenticationDefaults.AuthenticationScheme));
 await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme,p,new AuthenticationProperties{IsPersistent=req.RememberMe,ExpiresUtc=session.Expires});return Ok(new{id=u.Id,name=u.Name,role=u.Role.Name});
 }
 [Authorize,HttpGet("me")]public async Task<object> Me(){var u=await db.Users.Include(x=>x.Role).SingleAsync(x=>x.Id==Uid);return new{id=u.Id,name=u.Name,fullName=u.FullName,email=u.Email,role=u.Role.Name,u.Enabled,u.Created,u.LastLogin};}
 public record Profile(string FullName,string Email);
 [Authorize,HttpPut("profile")]public async Task<IActionResult> ProfileUpdate(Profile r){if(r.FullName.Length>160||r.Email.Length>254||!new System.ComponentModel.DataAnnotations.EmailAddressAttribute().IsValid(r.Email))return BadRequest();if(await db.Users.AnyAsync(x=>x.Id!=Uid&&x.Email==r.Email.ToLower()))return Conflict();var u=await db.Users.FindAsync(Uid);u!.FullName=r.FullName.Trim();u.Email=r.Email.ToLowerInvariant();u.EmailConfirmed=false;await db.SaveChangesAsync();return Ok();}
 [Authorize,HttpPost("logout")]public async Task<IActionResult> Logout(){var id=User.FindFirstValue("session");var s=await db.UserSessions.FindAsync(id);if(s!=null)s.Revoked=true;await db.SaveChangesAsync();await HttpContext.SignOutAsync();return Ok();}
 public record PasswordChange(string CurrentPassword,string NewPassword);
 [Authorize,HttpPost("password")]public async Task<IActionResult> Password(PasswordChange r){var u=await db.Users.FindAsync(Uid);var result=await users.ChangePasswordAsync(u!,r.CurrentPassword,r.NewPassword);if(!result.Succeeded)return BadRequest(new{error=string.Join(" ",result.Errors.Select(x=>x.Description))});await Revoke(Uid);Audit("Password changed",Uid);await db.SaveChangesAsync();await HttpContext.SignOutAsync();return Ok();}
 [Authorize,HttpGet("sessions")]public async Task<object> Sessions()=>await db.UserSessions.Where(x=>x.UserId==Uid).OrderByDescending(x=>x.Created).Select(x=>new{x.Id,x.Created,x.Expires,x.LastSeen,x.Revoked,current=x.Id==User.FindFirstValue("session")}).ToListAsync();
 [Authorize,HttpDelete("sessions/{id}")]public async Task<IActionResult> RevokeSession(string id){var s=await db.UserSessions.FirstOrDefaultAsync(x=>x.Id==id&&x.UserId==Uid);if(s==null)return NotFound();s.Revoked=true;Audit("Session revoked",Uid);await db.SaveChangesAsync();return Ok();}
 public record Reset(string Name,string Token,string NewPassword);
 [HttpPost("reset-password")]public async Task<IActionResult> ResetPassword(Reset r){var u=await users.FindByNameAsync(r.Name);if(u==null||!u.Enabled)return BadRequest(new{error="Invalid or expired reset token."});var result=await users.ResetPasswordAsync(u,r.Token,r.NewPassword);if(!result.Succeeded)return BadRequest(new{error="Invalid token or password does not meet policy."});await Revoke(u.Id);Audit("Password reset completed",u.Id);await db.SaveChangesAsync();return Ok();}
 [HttpPost("forgot-password")]public object Forgot()=>new{message="Ask your local administrator for a short-lived reset link. This offline system does not send email."};
 async Task Revoke(int id){foreach(var s in await db.UserSessions.Where(x=>x.UserId==id&&!x.Revoked).ToListAsync())s.Revoked=true;}
}
