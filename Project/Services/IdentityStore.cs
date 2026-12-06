using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
namespace LabMind;
// ASP.NET Core Identity over existing Users rows: existing PBKDF2 hashes remain compatible.
public sealed class LabUserStore(LabDb db):IUserPasswordStore<User>,IUserEmailStore<User>,IUserSecurityStampStore<User>{
 public void Dispose(){}
 public Task<string> GetUserIdAsync(User u,CancellationToken ct)=>Task.FromResult(u.Id.ToString());
 public Task<string?> GetUserNameAsync(User u,CancellationToken ct)=>Task.FromResult<string?>(u.Name);
 public Task SetUserNameAsync(User u,string? n,CancellationToken ct){u.Name=n??"";return Task.CompletedTask;}
 public Task<string?> GetNormalizedUserNameAsync(User u,CancellationToken ct)=>Task.FromResult<string?>(u.Name.ToUpperInvariant());
 public Task SetNormalizedUserNameAsync(User u,string? n,CancellationToken ct)=>Task.CompletedTask;
 public Task<User?> FindByIdAsync(string id,CancellationToken ct)=>int.TryParse(id,out var i)?db.Users.Include(x=>x.Role).FirstOrDefaultAsync(x=>x.Id==i,ct):Task.FromResult<User?>(null);
 public Task<User?> FindByNameAsync(string n,CancellationToken ct)=>db.Users.Include(x=>x.Role).FirstOrDefaultAsync(x=>x.Name==n.ToLower(),ct);
 public async Task<IdentityResult> CreateAsync(User u,CancellationToken ct){db.Users.Add(u);await db.SaveChangesAsync(ct);return IdentityResult.Success;}
 public async Task<IdentityResult> UpdateAsync(User u,CancellationToken ct){db.Users.Update(u);await db.SaveChangesAsync(ct);return IdentityResult.Success;}
 public Task<IdentityResult> DeleteAsync(User u,CancellationToken ct){u.Enabled=false;return UpdateAsync(u,ct);}
 public Task SetPasswordHashAsync(User u,string? h,CancellationToken ct){u.PasswordHash=h??"";return Task.CompletedTask;}
 public Task<string?> GetPasswordHashAsync(User u,CancellationToken ct)=>Task.FromResult<string?>(u.PasswordHash);
 public Task<bool> HasPasswordAsync(User u,CancellationToken ct)=>Task.FromResult(u.PasswordHash.Length>0);
 public Task SetEmailAsync(User u,string? e,CancellationToken ct){u.Email=e??"";return Task.CompletedTask;}
 public Task<string?> GetEmailAsync(User u,CancellationToken ct)=>Task.FromResult<string?>(u.Email);
 public Task<bool> GetEmailConfirmedAsync(User u,CancellationToken ct)=>Task.FromResult(u.EmailConfirmed);
 public Task SetEmailConfirmedAsync(User u,bool c,CancellationToken ct){u.EmailConfirmed=c;return Task.CompletedTask;}
 public Task<User?> FindByEmailAsync(string e,CancellationToken ct)=>db.Users.FirstOrDefaultAsync(x=>x.Email==e.ToLower(),ct);
 public Task<string?> GetNormalizedEmailAsync(User u,CancellationToken ct)=>Task.FromResult<string?>(u.Email.ToUpperInvariant());
 public Task SetNormalizedEmailAsync(User u,string? e,CancellationToken ct)=>Task.CompletedTask;
 public Task SetSecurityStampAsync(User u,string s,CancellationToken ct){u.SecurityStamp=s;return Task.CompletedTask;}
 public Task<string?> GetSecurityStampAsync(User u,CancellationToken ct)=>Task.FromResult<string?>(u.SecurityStamp);
}
public class UserSession{public string Id{get;set;}=Guid.NewGuid().ToString("N");public int UserId{get;set;}public DateTime Created{get;set;}=DateTime.UtcNow;public DateTime Expires{get;set;}public DateTime LastSeen{get;set;}=DateTime.UtcNow;public bool Revoked{get;set;}}
public class RequestMetric{public int Id{get;set;}public int UserId{get;set;}public DateTime Created{get;set;}=DateTime.UtcNow;public string Mode{get;set;}="";public string Language{get;set;}="";public int? CategoryId{get;set;}public bool Answered{get;set;}public bool Failed{get;set;}public double TotalMs{get;set;}public double FirstTokenMs{get;set;}public double GenerationMs{get;set;}public double RetrievalMs{get;set;}public double TokensPerSecond{get;set;}public string StagesJson{get;set;}="{}";}
