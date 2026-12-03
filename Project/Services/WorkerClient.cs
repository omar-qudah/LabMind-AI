using System.Text.Json;using System.Net.Http.Json;
namespace LabMind;
public class WorkerClient{
 readonly HttpClient client;
 public WorkerClient(IConfiguration cfg){client=new HttpClient{BaseAddress=new Uri("http://127.0.0.1:5113"),Timeout=TimeSpan.FromMinutes(10)};client.DefaultRequestHeaders.Add("X-Worker-Key",cfg["WorkerToken"]);}
 public async Task<JsonElement> Post(string route,object body,CancellationToken ct=default){
 for(int attempt=0;;attempt++){try{
 var r=await client.PostAsync(route,new StringContent(JsonSerializer.Serialize(body),System.Text.Encoding.UTF8,"application/json"),ct);
 if(!r.IsSuccessStatusCode)throw new InvalidOperationException(await r.Content.ReadAsStringAsync(ct));
 return await r.Content.ReadFromJsonAsync<JsonElement>(cancellationToken:ct);
 }catch(HttpRequestException) when(attempt<2){await Task.Delay(300*(attempt+1),ct);}}
 }
 public async Task<JsonElement> SerializedPost(string route,object body,CancellationToken ct=default){await RagService.GenerationGate.WaitAsync(ct);try{return await Post(route,body,ct);}finally{RagService.GenerationGate.Release();}}
 public async Task<JsonElement> Health()=>await client.GetFromJsonAsync<JsonElement>("/health");
}
