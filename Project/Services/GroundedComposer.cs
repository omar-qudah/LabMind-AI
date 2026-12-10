using System.Text.Json;using System.Text.RegularExpressions;using System.Diagnostics;
namespace LabMind;
public record ComposedAnswer(string Answer,bool Accepted,string Reason,double GenerationMs,double FirstTokenMs,double TokensPerSecond,bool ModelUsed=true);
/// <summary>The LLM selects and orders complete approved clauses. It cannot synthesize a new medical claim.</summary>
public class GroundedComposer(IHttpClientFactory factory){
 public const string SystemPrompt="Organize the approved evidence as clear bullets in the requested language. Include every approved clause exactly once, with the most relevant facts first. No introduction, invented facts, diagnoses, treatment or new recommendations.";
 public static string[] Clauses(string facts){
  var result=new List<string>();
  foreach(var raw in facts.Replace("\r","").Split('\n')){
   var line=Regex.Replace(raw.Trim(),@"^[-*•]\s*","");line=line.Replace("**","").Trim();
   if(line.Length==0||line.EndsWith(':'))continue;
   foreach(var piece in Regex.Split(line,@"(?<!\b[A-Za-z]\.)(?<=[.!?؟])\s+")){
    var text=Regex.Replace(piece,@"\s+"," ").Trim();if(text.Length<3)continue;
    if(!Regex.IsMatch(text,@"[.!?؟]$"))text+=".";
    result.Add(text);
   }
  }
  return result.Distinct().Take(16).ToArray();
 }
 static string[] Variants(string[] clauses)=>Enumerable.Range(0,clauses.Length).Select(i=>string.Join("\n",clauses.Skip(i).Concat(clauses.Take(i)).Select(c=>"- "+c))).ToArray();
 static string Grammar(string[] clauses)=>"root ::= "+string.Join(" | ",Variants(clauses).Select(c=>JsonSerializer.Serialize(c)))+"\n";
 public static bool Validate(string answer,string[] clauses)=>Variants(clauses).Contains(answer.Trim(),StringComparer.Ordinal);
 public async Task<ComposedAnswer> Compose(string question,string approvedFacts,bool ar,int maxTokens,CancellationToken ct,Func<string,object,Task>? emit=null){
  var watch=Stopwatch.StartNew();var client=factory.CreateClient("llm");int used=0;
  var clauses=Clauses(approvedFacts).Take(8).TakeWhile(line=>(used+=line.Length+1)<=1800).ToArray();
  if(clauses.Length==0)return new("",false,"no-approved-clauses",0,0,0,false);
  int budget=Math.Clamp(maxTokens,80,300);
  while(clauses.Length>0){
   using var tr=await client.PostAsJsonAsync("/tokenize",new{content=Variants(clauses)[0]},ct);tr.EnsureSuccessStatusCode();
   using var tokenDoc=JsonDocument.Parse(await tr.Content.ReadAsStringAsync(ct));
   if(tokenDoc.RootElement.GetProperty("tokens").GetArrayLength()+8<=budget)break;
   clauses=clauses[..^1];
  }
  if(clauses.Length==0)return new("",false,"clause-exceeds-token-budget",watch.Elapsed.TotalMilliseconds,0,0,false);
  var facts=string.Join("\n",clauses);
  // The model makes the same bounded ordering decision as the full-clause grammar,
  // but returns a compact index. Rendering approved clauses avoids re-decoding their
  // full text, preserves every number/negation, and is explicitly disclosed as organization.
  var planGrammar="root ::= "+string.Join(" | ",Enumerable.Range(0,clauses.Length).Select(i=>JsonSerializer.Serialize(i.ToString())))+"\n";
  var output=await LocalGeneration.Run(client,new{messages=new[]{new{role="system",content=SystemPrompt+" /no_think"},new{role="user",content="APPROVED CLAUSES (zero-based):\n"+string.Join("\n",clauses.Select((c,i)=>i+": "+c))+"\nQUESTION: "+question[..Math.Min(question.Length,350)]+"\nLANGUAGE: "+(ar?"Arabic":"English")+"\nReturn only the zero-based index of the clause that should come first; all other clauses follow in cyclic source order. /no_think"}},temperature=0,max_tokens=8,stream=true,cache_prompt=true,grammar=planGrammar,chat_template_kwargs=new{enable_thinking=false}},null,ct,true);
  bool valid=int.TryParse(output.Raw.Trim(),out var start)&&start>=0&&start<clauses.Length;
  var answer=valid?Variants(clauses)[start]:"";double rate=0;
  if(output.Timings is {} timings&&timings.TryGetProperty("predicted_per_second",out var r))rate=r.GetDouble();
  return new(answer,valid,valid?"":"no-complete-approved-clause",watch.Elapsed.TotalMilliseconds,output.FirstTokenMs,rate);
 }
}
