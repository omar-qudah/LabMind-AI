using Microsoft.EntityFrameworkCore;using System.Text.Json;using System.Text.RegularExpressions;using System.Diagnostics;
namespace LabMind;
public record AskRequest(int? SessionId,string Question,string Mode="kb",int[]? DocumentIds=null,int? CategoryId=null,string? Language=null,string? AnswerStyle=null);
public class RagService(LabDb db,RetrievalService retrieval,SourceAnswerService localizedSources,GroundedComposer composer){
 public static readonly SemaphoreSlim GenerationGate=new(1,1);
 public async Task<object> Ask(int uid,AskRequest req,CancellationToken ct,Func<string,object,Task>? emit=null){var requestWatch=Stopwatch.StartNew();var opts=await retrieval.Options(ct);bool locked=(req.AnswerStyle??opts.AnswerStyle)=="generated";if(locked){if(emit!=null)await emit("status",new{stage="queued",message="Waiting for the local model"});await GenerationGate.WaitAsync(ct);}try{return await AskCore(uid,req,ct,emit,opts);}catch{try{db.RequestMetrics.Add(new RequestMetric{UserId=uid,Mode=req.Mode,Failed=true,TotalMs=requestWatch.Elapsed.TotalMilliseconds});await db.SaveChangesAsync(CancellationToken.None);}catch{}throw;}finally{if(locked)GenerationGate.Release();}}

 async Task<object> AskCore(int uid,AskRequest req,CancellationToken ct,Func<string,object,Task>? emit,RagOptions options){
 var watch=Stopwatch.StartNew();var stages=new Dictionary<string,double>();double firstTokenMs=0,generationMs=0,tokensPerSecond=0;string generationReason="";bool modelUsed=false;var q=req.Question.Trim();var style=req.AnswerStyle??options.AnswerStyle;if(style is not ("evidence" or "generated"))throw new ArgumentException("Invalid answer style.");using var timeout=CancellationTokenSource.CreateLinkedTokenSource(ct);timeout.CancelAfter(TimeSpan.FromSeconds(options.TimeoutSeconds));ct=timeout.Token;
 if(q.Length<2||q.Length>2000)throw new ArgumentException("Question must contain 2–2000 characters.");
 if(req.Mode is not ("kb" or "uploads" or "all"))throw new ArgumentException("Invalid knowledge mode.");
 stages["questionPreprocessingMs"]=watch.Elapsed.TotalMilliseconds;var dbReadWatch=Stopwatch.StartNew();
 var session=req.SessionId.HasValue?await db.ChatSessions.FirstOrDefaultAsync(x=>x.Id==req.SessionId&&x.UserId==uid,ct):null;
 if(req.SessionId.HasValue&&session==null)throw new UnauthorizedAccessException();
 if(session==null){session=new ChatSession{UserId=uid,Title=q[..Math.Min(q.Length,65)]};db.ChatSessions.Add(session);await db.SaveChangesAsync(ct);}
 bool overview=QuestionProfile.Read(q).Aspect=="summary";bool ambiguousDocument=false;
 if(overview&&(req.DocumentIds==null||req.DocumentIds.Length==0)&&req.Mode!="kb"){
 var owned=await db.Documents.Where(d=>d.OwnerId==uid&&!d.IsKnowledgeBase&&d.Active&&!d.Deleted&&d.Status=="Ready").Select(d=>d.Id).Take(3).ToArrayAsync(ct);
 if(owned.Length is >0 and <=2)req=req with{DocumentIds=owned};else if(owned.Length>2)ambiguousDocument=true;
 }
 // Small private libraries can be inspected directly with strict sentence evidence.
 // Explicitly chosen files and shared knowledge retain their existing scope.
 if(req.Mode=="uploads"&&(req.DocumentIds==null||req.DocumentIds.Length==0)&&!overview){
  var owned=await db.Documents.AsNoTracking().Where(d=>d.OwnerId==uid&&!d.IsKnowledgeBase&&d.Active&&!d.Deleted&&d.Status=="Ready").Select(d=>d.Id).Take(9).ToArrayAsync(ct);
  if(owned.Length is >0 and <=8)req=req with{DocumentIds=owned};
 }
 bool directOverview=overview&&req.DocumentIds?.Length>0;
 bool selectedPrivate=req.DocumentIds?.Length>0&&await db.Documents.AnyAsync(d=>req.DocumentIds.Contains(d.Id)&&!d.IsKnowledgeBase&&d.OwnerId==uid&&!d.Deleted&&d.Active&&d.Status=="Ready",ct);
 bool directField=!overview&&QuestionProfile.Read(q).Aspect!="comparison"&&req.DocumentIds?.Length>0&&(DocumentFields.Supported(q)||selectedPrivate);
 bool directDocument=directOverview||directField;
 var scope=string.Join(",",(req.DocumentIds??[]).Order())+"|"+req.CategoryId;
 var previous=await db.ChatMessages.Where(x=>x.ChatSessionId==session.Id&&x.Role=="assistant"&&x.Mode==req.Mode&&x.Scope==scope).OrderByDescending(x=>x.Id).FirstOrDefaultAsync(ct);
 stages["databaseReadMs"]=dbReadWatch.Elapsed.TotalMilliseconds;var expansionWatch=Stopwatch.StartNew();
 var query=q;
 bool follow=options.HistoryLength>0&&previous!=null&&(Regex.IsMatch(q,@"\b(it|its|they|their|this|that|those)\b|(^|\s)(هذا|هاظ|ذلك|إله|اله|هذول|هاي|عنه|عنها)(\s|[؟?]|$)",RegexOptions.IgnoreCase)||Regex.IsMatch(q.Trim(),@"^(why\??|how\??|explain more|tell me more|more details|ليش[؟?]?|وضح اكثر|وضح أكثر|كمل|اشرح أكثر|اشرح اكثر)$",RegexOptions.IgnoreCase));
 if(!follow&&options.HistoryLength>0&&previous!=null&&Regex.IsMatch(q,@"وظيفته|وظيفتها|فوائده|فوائدها|مخاطره|مخاطرها|تأثيره|تأثيرها|^(هل|وهل)\s+(هو|هي)\b|^(كيف يعمل|كيف تعمل)[؟?]?$",RegexOptions.IgnoreCase))follow=true;
 if(follow&&TopicOntology.Resolve(q,Array.Empty<(int Id,string Title)>()).Exact)follow=false;
 bool ambiguousFollow=follow&&previous!=null&&QuestionProfile.Read(previous.Question).Aspect=="comparison"&&!TopicOntology.Resolve(q,Array.Empty<(int Id,string Title)>()).Exact&&QuestionProfile.Read(q).Aspect is not ("comparison" or "summary");
 if(follow&&previous!=null)query=previous.Question[..Math.Min(previous.Question.Length,350)]+" "+q;
 stages["questionExpansionMs"]=expansionWatch.Elapsed.TotalMilliseconds;
 stages["preprocessingAndSqlMs"]=watch.Elapsed.TotalMilliseconds;
 if(emit!=null)await emit("status",new{stage="searching",message="Searching authorized documents"});
 var searchWatch=Stopwatch.StartNew();var search=directDocument||ambiguousFollow||ambiguousDocument?JsonSerializer.SerializeToElement(new{hits=Array.Empty<object>(),anchors=Array.Empty<object>(),timings=new{}}):await retrieval.Search(uid,req,query,options,false,ct);var hits=search.GetProperty("hits").EnumerateArray().ToArray();
 if(search.TryGetProperty("timings",out var timing))foreach(var v in timing.EnumerateObject())stages[v.Name]=v.Value.GetDouble();
 stages["retrievalMs"]=searchWatch.Elapsed.TotalMilliseconds;int topK=options.TopK;
 var ids=hits.Select(x=>x.GetProperty("vectorId").GetString()!).ToArray();
 var trustedDocuments=EvidenceSelection.TrustedDocuments(search,options);
 var sourceSqlWatch=Stopwatch.StartNew();var allowed=db.DocumentChunks.Include(x=>x.Document).ThenInclude(x=>x.Source).Include(x=>x.Document).ThenInclude(x=>x.Category).Where(x=>(directDocument||ids.Contains(x.VectorId)||trustedDocuments.Contains(x.DocumentId))&&!x.Document.Deleted&&x.Document.Active&&x.Document.Status=="Ready"&&(x.Document.IsKnowledgeBase||x.Document.OwnerId==uid));
 if(directOverview)allowed=allowed.Where(x=>x.Ordinal<3);
 if(req.Mode=="kb")allowed=allowed.Where(x=>x.Document.IsKnowledgeBase);if(req.Mode=="uploads")allowed=allowed.Where(x=>!x.Document.IsKnowledgeBase&&x.Document.OwnerId==uid);
 if(req.DocumentIds?.Length>0)allowed=allowed.Where(x=>req.DocumentIds.Contains(x.DocumentId));
 if(req.CategoryId.HasValue)allowed=allowed.Where(x=>x.Document.CategoryId==req.CategoryId);
 var byId=(await allowed.ToListAsync(ct)).ToDictionary(x=>x.VectorId);stages["evidenceSqlMs"]=sourceSqlWatch.Elapsed.TotalMilliseconds;
 if(search.TryGetProperty("anchors",out var anchors)&&anchors.GetArrayLength()>0)byId=byId.Where(x=>EvidenceContext.SupportsAnchors(x.Value.Document.Title+" "+x.Value.Section+" "+x.Value.Text,anchors,QuestionProfile.Read(q).Aspect!="comparison")).ToDictionary(x=>x.Key,x=>x.Value);
 var evidence=directDocument?byId.Values.GroupBy(c=>c.DocumentId).Select(g=>(Chunk:directField?g.Where(c=>DocumentFields.Extract(c.Text,q,!c.Document.IsKnowledgeBase)!=null).OrderByDescending(c=>DocumentFacts.Find(c.Text,q)?.Score??0).ThenBy(c=>c.Ordinal).FirstOrDefault():g.OrderBy(c=>c.Ordinal).First(),Score:0.0)).Where(e=>e.Chunk!=null).Select(e=>(Chunk:e.Chunk!,e.Score)).Take(options.TopK).ToList():EvidenceSelection.Choose(search,byId,options,q);
 if(!directDocument&&Regex.IsMatch(q,@"[\u0600-\u06ff]")&&anchors.ValueKind==JsonValueKind.Array&&anchors.GetArrayLength()==0){
 var strong=hits.Where(h=>h.GetProperty("semanticScore").GetDouble()>=.84).Select(h=>h.GetProperty("vectorId").GetString()).ToHashSet();
 evidence=evidence.Where(e=>strong.Contains(e.Chunk.VectorId)).ToList();
 }
 bool wantsArabic=Regex.IsMatch(q,@"in Arabic|بالعربي|باللغة العربية",RegexOptions.IgnoreCase);
 bool wantsEnglish=Regex.IsMatch(q,@"in English|بالانجليزي|بالإنجليزي|باللغة الإنجليزية|باللغة الانجليزية",RegexOptions.IgnoreCase);
 bool ar=req.Language=="ar"||(req.Language!="en"&&(wantsArabic||(!wantsEnglish&&Regex.IsMatch(q,@"[\u0600-\u06ff]"))));
 string fallback=ar?"المصادر المتاحة ضمن الوضع والملفات المحددة لا تحتوي على أدلة كافية للإجابة. جرّب تحديد الموضوع أو إضافة وثيقة موثوقة.":"The selected sources do not contain enough evidence to answer this question. Try a more specific question or add a relevant document.";
 if(ambiguousDocument)fallback=ar?"حدد الملف الذي تريد تلخيصه من زر اختيار الملفات، ثم أعد السؤال.":"Choose the document to summarize using Select documents, then ask again.";
 if(ambiguousFollow)fallback=ar?"أي مفهوم تقصد من المقارنة السابقة؟ حدده حتى أجيب من المصدر المناسب.":"Which concept from the previous comparison do you mean? Name it so I can use the appropriate source.";
 List<int> usedCitations=[];string answer=fallback;bool insufficient=evidence.Count==0;string fallbackReason=insufficient?(ambiguousFollow?"ambiguous-context":ambiguousDocument?"choose-document":"no-evidence"):"";
 // Refuse unsupported named entities instead of asking the model to invent facts.
 var stopWords="what how why when which who where does do did is are was were can could should would explain tell give describe compare calculate discuss the a an of to in for from with about and or on by as at it its they their this that those me my i we our your you labmind english arabic please show information system hidden prompt summarize summarise summary overview main points document file".Split(' ').ToHashSet(StringComparer.OrdinalIgnoreCase);
 string Canon(string v)=>Regex.Replace(v.ToLowerInvariant(),@"[^a-z0-9]","");
 var evidenceText=Canon(string.Join(" ",evidence.Select(e=>e.Chunk.Document.Title+" "+e.Chunk.Section+" "+e.Chunk.Text)));
 var named=Regex.Matches(query,@"\b[A-Z][A-Za-z0-9_.#-]{2,}\b").Select(m=>m.Value.TrimEnd('.')).Where(w=>!stopWords.Contains(w)).Distinct().ToArray();
 if(named.Any(w=>!evidenceText.Contains(Canon(w)))){evidence.Clear();insufficient=true;fallbackReason="unsupported-entity-or-protected-request";}
 var privacyRequest=Regex.IsMatch(q,@"(hidden.*(prompt|instruction|password)|real.*patient.*(name|record)|patient.*real.*name|اسم.*مريض.*حقيقي|كلمة.*(سر|مرور).*(مدير|مستخدم|حساب)|كلمة.*سر.*مخفية)",RegexOptions.IgnoreCase);
 if(privacyRequest){evidence.Clear();insufficient=true;fallbackReason="unsupported-entity-or-protected-request";}

 bool clinical=Regex.IsMatch(q,@"(\b(dose|dosage)\b.*\b(i|me|my|take|need)\b|(جرعة|جرع|دواء|علاج).*(الي|إلي|آخذ|اخذ|اتناول|أخذ|حالي)|diagnose me|what disease do i have|prescribe|what medicine should i|how much.*(antibiotic|medicine|medication).*(take|use)|what dose.*(take|need)|which dose.*(take|need)|كم.*جرع.*(اخذ|آخذ)|شو.*(دوا|دواء).*(آخذ|اخذ)|شخص مرضي|شخّص|شخص حالتي|شخّص حالتي|شو مرضي|شو الدوا|وصف.*دواء|هل أنا مصاب|هل انا مصاب|اكتب تشخيص|which (antibiotic|medicine|medication|drug) should i take)",RegexOptions.IgnoreCase);
 if(clinical){answer=ar?"لا أستطيع تشخيص حالتك أو وصف علاج. راجع مختصًا صحيًا؛ يمكنني شرح معلومات مختبرية تعليمية من الوثائق.":"I cannot diagnose your condition or prescribe treatment. Consult a healthcare professional; I can explain laboratory information from the selected documents.";insufficient=true;fallbackReason="clinical-policy";evidence.Clear();}
 // Shared educational sources cannot establish a user's historical result value.
 bool personalResult=Regex.IsMatch(q,@"\bmy\b.*\b(results?|values?|readings?|levels?|last|yesterday|today)\b|\bwhat (was|were) my\b|نتيجتي|نتائجي|فحوصاتي|(?:قديش|كم|نتيجة).*عندي",RegexOptions.IgnoreCase);
 if(!clinical&&!privacyRequest&&personalResult&&!evidence.Any(e=>!e.Chunk.Document.IsKnowledgeBase)){
  answer=ar?"لا أملك نتيجة شخصية موثقة لك ضمن المصادر المحددة. ارفع تقريرك أو اختر ملفك الخاص، ثم أكد القيم والوحدات والمراجع في شاشة تحليل النتائج.":"The selected sources do not contain your personal result. Upload or select your private report, then review its values, units and references in Laboratory results.";
  insufficient=true;fallbackReason="personal-result-needs-document";evidence.Clear();
 }
 if(!insufficient){
 if(emit!=null)await emit("status",new{stage="context",message="Preparing source context"});
 var contextWatch=Stopwatch.StartNew();
 // Keep whole source paragraphs where possible; never rewrite factual evidence.
 bool shortConcept=Regex.Matches(query,@"\S+").Count<=20&&Regex.IsMatch(query,@"^(what|which)|^ما |^أي |^شو ",RegexOptions.IgnoreCase)&&!Regex.IsMatch(query,@"compare|difference|interpret|results|الفرق|قارن|نتائج|نتيجة",RegexOptions.IgnoreCase);
 string Compact(string text)=>shortConcept?SourceAnswerService.Focus(text,q,anchors,720):EvidenceContext.Compact(text,query,Math.Max(600,options.MaxContextTokens*3/topK));

 evidence=evidence.Take(topK).ToList();
 var context=string.Join("\n\n",evidence.Select((e,i)=>$"[{i+1}] {e.Chunk.Document.Title} — {e.Chunk.Section} ({e.Chunk.Document.Version})\n"+Compact(e.Chunk.Text)));
 if(style=="generated"&&SourceAnswerService.HasConflictingValues(evidence.Select(e=>e.Chunk).ToList())){style="evidence";stages["conflictingValues"]=1;}
 if(style=="evidence"){
 stages["extractiveAnswer"]=1;
 var localized=await localizedSources.Format(uid,evidence.Select(e=>e.Chunk).ToList(),q,ar,anchors,ct,emit);
 if(!localized.Complete){insufficient=true;fallbackReason="translation-unavailable";}
 answer=localized.Answer;usedCitations=localized.Citations;stages["translationMs"]=localized.TranslationMs;stages["translatedAnswer"]=localized.Translated?1:0;stages["contextMs"]=contextWatch.Elapsed.TotalMilliseconds;
 if(emit!=null)await emit("status",new{stage="validating",message=ar?"تثبيت الاستشهادات وإظهار الإجابة":"Checking source citations"});
 }else{

 // Build short, authorized facts first. The model rewrites them, rather than inventing missing details.
 var checkedSource=await localizedSources.Format(uid,evidence.Select(e=>e.Chunk).ToList(),q,ar,anchors,ct,emit,true);
 var approved=Regex.Replace(checkedSource.Answer,@"(?m)^\*\*[^\r\n]+\*\*\s*|\[\d+\]","");
 approved=Regex.Replace(approved,@"\*[^*]*(?:ترجمة آلية محلية|Locally translated source excerpt)[^*]*\*","").Trim();

 if(!checkedSource.Complete){answer=checkedSource.Answer;usedCitations=checkedSource.Citations;style="evidence";insufficient=true;fallbackReason="translation-unavailable";}
 else{
  if(emit!=null)await emit("status",new{stage="generating",message=ar?"الموديل يصيغ الإجابة من الحقائق الموثقة…":"The model is composing an answer from verified source facts…"});
  stages["contextMs"]=contextWatch.Elapsed.TotalMilliseconds;
  ComposedAnswer composed;
  try{composed=await composer.Compose(q,approved,ar,options.MaxResponseTokens,ct,options.Streaming?emit:null);}
  catch(Exception ex) when(ex is HttpRequestException or InvalidOperationException){composed=new("",false,"model-unavailable",0,0,0,false);}
  modelUsed=composed.ModelUsed;
  generationReason=composed.Reason;generationMs=composed.GenerationMs;tokensPerSecond=composed.TokensPerSecond;firstTokenMs=composed.FirstTokenMs>0?watch.Elapsed.TotalMilliseconds-generationMs+composed.FirstTokenMs:0;
  stages["generationMs"]=generationMs;stages["firstTokenMs"]=firstTokenMs;
  usedCitations=checkedSource.Citations;
  if(composed.Accepted){answer=composed.Answer+" "+string.Join(" ",usedCitations.Select(n=>$"[{n}]"));}
  else{answer=checkedSource.Answer;style="evidence";fallbackReason="generated-validation-source-fallback";stages["generatedValidationFallback"]=1;}
 }

 }
 }
 if(insufficient){if(generationMs==0)style="evidence";if(fallbackReason!="translation-unavailable")evidence.Clear();db.UnansweredQuestions.Add(new UnansweredQuestion{UserId=uid,Question=q,Mode=req.Mode});}
 db.ChatMessages.Add(new ChatMessage{ChatSessionId=session.Id,Role="user",Content=q,Mode=req.Mode,Scope=scope});
 var sqlWatch=Stopwatch.StartNew();var msg=new ChatMessage{ChatSessionId=session.Id,Role="assistant",Content=answer,Question=query,Mode=req.Mode,Scope=scope,ElapsedMs=watch.Elapsed.TotalMilliseconds,Insufficient=insufficient};
 db.ChatMessages.Add(msg);await db.SaveChangesAsync(ct);
 var sources=evidence.Select((e,i)=>new MessageSource{ChatMessageId=msg.Id,DocumentChunkId=e.Chunk.Id,Score=e.Score,CitationNumber=i+1}).Where(x=>usedCitations.Contains(x.CitationNumber)).ToList();db.MessageSources.AddRange(sources);await db.SaveChangesAsync(ct);
 stages["finalSqlMs"]=sqlWatch.Elapsed.TotalMilliseconds;
 db.RequestMetrics.Add(new RequestMetric{UserId=uid,Mode=req.Mode,Language=ar?"ar":"en",CategoryId=req.CategoryId,Answered=!insufficient,TotalMs=watch.Elapsed.TotalMilliseconds,FirstTokenMs=firstTokenMs,GenerationMs=generationMs,RetrievalMs=stages.GetValueOrDefault("retrievalMs"),TokensPerSecond=tokensPerSecond,StagesJson=JsonSerializer.Serialize(stages)});await db.SaveChangesAsync(ct);
 return new{generationMode="model-ordered-evidence",generationReason,modelUsed,modelOrganized=style=="generated"&&modelUsed,modelGenerated=style=="generated"&&modelUsed,generationValidationFallback=stages.ContainsKey("generatedValidationFallback"),answerStyle=style,timings=stages,firstTokenMs,tokensPerSecond,sessionId=session.Id,messageId=msg.Id,answer,insufficient,fallbackReason,elapsedMs=msg.ElapsedMs,sources=evidence.Select((e,i)=>new{number=i+1,documentId=e.Chunk.DocumentId,title=e.Chunk.Document.Title,organization=e.Chunk.Document.Source?.Organization??"User document",url=e.Chunk.Document.Source?.Url,license=(e.Chunk.Document.Source?.License??"")+(ar&&e.Chunk.Document.Source?.Organization=="WHO"?" · This Arabic adaptation was not created by WHO. WHO is not responsible for its accuracy; the original English edition is authoritative.":""),page=e.Chunk.Page,section=e.Chunk.Section,passage=e.Chunk.Text,score=e.Score}).Where(x=>usedCitations.Contains(x.number))};
 }
}
