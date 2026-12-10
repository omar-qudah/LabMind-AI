using Microsoft.AspNetCore.RateLimiting;
using LabMind;
using Microsoft.EntityFrameworkCore;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.DataProtection;
using Microsoft.AspNetCore.Http.Features;
using Microsoft.AspNetCore.Identity;
using System.Text.Json;
var b=WebApplication.CreateBuilder(args);
b.Configuration.AddJsonFile(@"D:\LabMind\private.settings.json",optional:false,reloadOnChange:false);
b.Services.AddDbContext<LabDb>(o=>o.UseSqlServer(b.Configuration.GetConnectionString("LabMind")));
b.Services.AddScoped<DocumentRepository>();b.Services.AddControllers();b.Services.AddSingleton<WorkerClient>();b.Services.AddScoped<RagService>();b.Services.AddHostedService<IndexingService>();
b.Services.AddHttpClient("llm",c=>{c.BaseAddress=new Uri("http://127.0.0.1:5114");c.Timeout=TimeSpan.FromMinutes(4);c.DefaultRequestHeaders.Add("Authorization","Bearer "+b.Configuration["LlmToken"]);});
b.Services.Configure<FormOptions>(o=>o.MultipartBodyLengthLimit=60*1024*1024);
b.Services.AddDataProtection().PersistKeysToFileSystem(new DirectoryInfo(@"D:\LabMind\Cache\keys")).SetApplicationName("LabMind");
b.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme).AddCookie(o=>{o.Events.OnValidatePrincipal=async c=>{var db=c.HttpContext.RequestServices.GetRequiredService<LabDb>();var id=c.Principal?.FindFirst(System.Security.Claims.ClaimTypes.NameIdentifier)?.Value;var role=c.Principal?.FindFirst(System.Security.Claims.ClaimTypes.Role)?.Value;var stamp=c.Principal?.FindFirst("stamp")?.Value;var sid=c.Principal?.FindFirst("session")?.Value;if(!int.TryParse(id,out var uid)||!await db.Users.AnyAsync(u=>u.Id==uid&&u.Enabled&&u.Role.Name==role&&u.SecurityStamp==stamp)||!await db.UserSessions.AnyAsync(s=>s.Id==sid&&s.UserId==uid&&!s.Revoked&&s.Expires>DateTime.UtcNow)){c.RejectPrincipal();return;}await db.UserSessions.Where(s=>s.Id==sid&&s.LastSeen<DateTime.UtcNow.AddMinutes(-5)).ExecuteUpdateAsync(s=>s.SetProperty(x=>x.LastSeen,DateTime.UtcNow));};o.Cookie.Name="LabMind.Session";o.Cookie.HttpOnly=true;o.Cookie.SameSite=SameSiteMode.Strict;o.ExpireTimeSpan=TimeSpan.FromHours(8);o.Events.OnRedirectToLogin=c=>{c.Response.StatusCode=401;return Task.CompletedTask;};o.Events.OnRedirectToAccessDenied=c=>{c.Response.StatusCode=403;return Task.CompletedTask;};});
b.Services.AddIdentityCore<User>(o=>{o.Password.RequiredLength=12;o.Password.RequireDigit=true;o.Password.RequireLowercase=true;o.Password.RequireUppercase=true;o.Password.RequireNonAlphanumeric=false;}).AddUserStore<LabUserStore>().AddDefaultTokenProviders();
b.Services.Configure<DataProtectionTokenProviderOptions>(o=>o.TokenLifespan=TimeSpan.FromMinutes(30));
b.Services.AddRateLimiter(o=>{o.RejectionStatusCode=429;o.GlobalLimiter=System.Threading.RateLimiting.PartitionedRateLimiter.Create<HttpContext,string>(ctx=>ctx.Request.Path.StartsWithSegments("/api/auth")?System.Threading.RateLimiting.RateLimitPartition.GetFixedWindowLimiter(ctx.Connection.RemoteIpAddress?.ToString()??"local",_=>new System.Threading.RateLimiting.FixedWindowRateLimiterOptions{PermitLimit=30,Window=TimeSpan.FromMinutes(1)}):System.Threading.RateLimiting.RateLimitPartition.GetNoLimiter("other"));o.AddConcurrencyLimiter("chat",x=>{x.PermitLimit=2;x.QueueLimit=3;x.QueueProcessingOrder=System.Threading.RateLimiting.QueueProcessingOrder.OldestFirst;});});
b.Services.AddScoped<GroundedComposer>();b.Services.AddScoped<SourceAnswerService>();b.Services.AddScoped<RetrievalService>();b.Services.AddAuthorization();
var app=b.Build();
using(var scope=app.Services.CreateScope()){
 var db=scope.ServiceProvider.GetRequiredService<LabDb>();await db.Database.MigrateAsync();
 if(!await db.Roles.AnyAsync()){db.Roles.AddRange(new Role{Name="Admin"},new Role{Name="User"});await db.SaveChangesAsync();}
 if(!await db.Users.AnyAsync()){
 var password=Convert.ToBase64String(System.Security.Cryptography.RandomNumberGenerator.GetBytes(18))+"aA1!";
 var user=new User{Name="admin",Created=DateTime.UtcNow,RoleId=(await db.Roles.SingleAsync(x=>x.Name=="Admin")).Id};
 user.PasswordHash=new PasswordHasher<User>().HashPassword(user,password);db.Users.Add(user);await db.SaveChangesAsync();
 await File.WriteAllTextAsync(@"D:\LabMind\admin-access.txt","LabMind local administrator\nUsername: admin\nPassword: "+password+"\nChange password after first login. Keep this file private.\n");
 }
 if(!await db.ApplicationSettings.AnyAsync()){db.ApplicationSettings.AddRange(new ApplicationSetting{Key="Retrieval.TopK",Value="2"},new ApplicationSetting{Key="Retrieval.MinimumScore",Value="0.77"});await db.SaveChangesAsync();}
 if(!await db.DocumentCategories.AnyAsync()){foreach(var name in new[]{"General laboratory","Hematology / CBC","Clinical chemistry","Liver / kidney","Lipids / diabetes","Immunology / serology","Microbiology / susceptibility","Hormones / thyroid","Urinalysis","Coagulation","Specimens / blood collection","Quality / calibration","Equipment / safety","LIS / interoperability","My documents"})db.DocumentCategories.Add(new DocumentCategory{Name=name});await db.SaveChangesAsync();}
}
app.UseExceptionHandler(handler=>handler.Run(async ctx=>{var ex=ctx.Features.Get<Microsoft.AspNetCore.Diagnostics.IExceptionHandlerFeature>()?.Error;ctx.Response.StatusCode=ex is UnauthorizedAccessException?403:ex is ArgumentException?400:ex is HttpRequestException?503:500;await ctx.Response.WriteAsJsonAsync(new{error=ex is ArgumentException?ex.Message:ex is HttpRequestException?"A local AI service is loading or unavailable. Check service status and retry.":"The request could not be completed. Check service status or contact the administrator."});}));
app.Use(async(ctx,next)=>{
 ctx.Response.Headers["X-Content-Type-Options"]="nosniff";ctx.Response.Headers["Referrer-Policy"]="no-referrer";
 ctx.Response.Headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'";
 if(ctx.Request.Method is not ("GET" or "HEAD" or "OPTIONS")){
  var origin=ctx.Request.Headers.Origin.ToString();
  if(ctx.Request.Headers["X-LabMind"]!="1"||(origin.Length>0&&origin!=$"{ctx.Request.Scheme}://{ctx.Request.Host}")){ctx.Response.StatusCode=403;return;}
 }await next();
});
app.UseRateLimiter();app.UseAuthentication();app.UseAuthorization();app.UseDefaultFiles();app.UseStaticFiles();app.MapControllers();app.Run();
