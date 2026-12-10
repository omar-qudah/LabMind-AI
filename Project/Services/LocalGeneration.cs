using System.Text;using System.Text.Json;using System.Text.RegularExpressions;using System.Diagnostics;
namespace LabMind;
public static class LocalGeneration{
 public static string PartialAnswer(string raw){
 var m=Regex.Match(raw,"\\\"answer\\\"\\s*:\\s*\\\"");if(!m.Success)return "";var start=m.Index+m.Length;var escaped=false;int end=raw.Length;
 for(int i=start;i<raw.Length;i++){if(escaped){escaped=false;continue;}if(raw[i]=='\\'){escaped=true;continue;}if(raw[i]=='"'){end=i;break;}}
 var s=raw[start..end];if(escaped)s=s[..^1];
 try{return JsonSerializer.Deserialize<string>("\""+s+"\"")??"";}catch{return "";}
 }
 public static async Task<(string Raw,JsonElement? Timings,double FirstTokenMs)> Run(HttpClient client,object body,Func<string,object,Task>? emit,CancellationToken ct,bool plain=false){
 var sw=Stopwatch.StartNew();using var request=new HttpRequestMessage(HttpMethod.Post,"/v1/chat/completions"){Content=JsonContent.Create(body)};
 using var response=await client.SendAsync(request,HttpCompletionOption.ResponseHeadersRead,ct);response.EnsureSuccessStatusCode();
 using var stream=await response.Content.ReadAsStreamAsync(ct);using var reader=new StreamReader(stream);var raw=new StringBuilder();string visible="";JsonElement? timings=null;double first=0;
 while(await reader.ReadLineAsync(ct) is {} line){
 if(!line.StartsWith("data: "))continue;var data=line[6..];if(data=="[DONE]")break;
 using var doc=JsonDocument.Parse(data);var root=doc.RootElement;
 if(root.TryGetProperty("timings",out var t))timings=t.Clone();
 if(!root.TryGetProperty("choices",out var choices)||choices.GetArrayLength()==0)continue;
 var choice=choices[0];if(!choice.TryGetProperty("delta",out var delta)||!delta.TryGetProperty("content",out var content)||content.ValueKind!=JsonValueKind.String)continue;
 var token=content.GetString();if(string.IsNullOrEmpty(token))continue;if(first==0)first=sw.Elapsed.TotalMilliseconds;raw.Append(token);
 var answer=plain?raw.ToString():PartialAnswer(raw.ToString());if(answer.Length>visible.Length&&answer.StartsWith(visible,StringComparison.Ordinal)){var added=answer[visible.Length..];visible=answer;if(emit!=null)await emit("token",new{text=added,provisional=true});}
 }
 return(raw.ToString(),timings,first);
 }
}
