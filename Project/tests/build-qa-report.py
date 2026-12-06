import pathlib,json,statistics,math,sys
R=pathlib.Path(r'D:\LabMind');L=R/'Logs/final-qa';sys.path.insert(0,str(R/'Project/tests'))
from client import Client
def rd(p):return json.loads((R/p).read_text(encoding='utf-8'))
def stat(v):
 v=sorted(v);return dict(n=len(v),meanMs=statistics.mean(v),medianMs=statistics.median(v),p95Ms=v[math.ceil(.95*len(v))-1],maximumMs=max(v)) if v else None
def pc(a,b):return f'{a}/{b} ({100*a/b:.1f}%)' if b else 'N/A'
def tab(h,rows):return '| '+' | '.join(h)+' |\n|'+'|'.join(['---']*len(h))+'|\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n'
def clean(x):
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if k not in ['sessionId','messageId','userId','ownerId','password','token']}
 if isinstance(x,list):return [clean(y) for y in x]
 return x
b=rd('Logs/final-qa-baseline/audited-results.json');a=rd('Logs/final-qa/results.json');h=rd('Logs/final-qa/holdout-results.json');f=rd('Logs/final-qa/fresh-results.json')
hr=rd('Logs/final-qa/holdout-source-review.json');fr=rd('Logs/final-qa/fresh-source-review.json')
sp=rd('Logs/final-qa/release-source-metrics.json');gp=rd('Logs/final-qa/release-generated-metrics.json')
ret=rd('Logs/final-qa/retrieval.json');oldret=rd('Logs/final-qa-baseline/retrieval.json')
snap=rd('Logs/final-qa/final-snapshot.json');cold=rd('Logs/final-qa/cold-start.json');res=rd('Logs/final-qa/resources.json')
integ=rd('Logs/upgrade-integration.json');fun=rd('Logs/final-regression.json');ui=rd('Logs/ui-polish.json');aui=rd('Logs/ui-upgrade.json')
supp=rd('Logs/final-supplemental.json');lang=rd('Logs/language-quality.json');stream=rd('Logs/streaming-cancellation.json');ctx=rd('Logs/final-qa/additional-context-sequences.json')
regs=rd('Logs/final-qa/final-regressions.json')
bun=next(x for x in gp if 'BUN' in x['question'])
regs=[x for x in regs if 'BUN' not in x['question']]+[dict(question=bun['question'],answer=bun['result']['answer'],fallbackReason=bun['result'].get('fallbackReason'),regressionPassed=not bun['result']['insufficient'] and 'urea' in bun['result']['answer'].lower() and 'red blood' not in bun['result']['answer'].lower())]
(L/'final-regressions.json').write_text(json.dumps(regs,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
c=Client();c.bootstrap();catalog={x['id']:x for x in c.call('manage/documents')}
for stem in ['evaluation','holdout-evaluation','fresh-evaluation']:
 p=R/('Project/tests/final-qa-'+stem+'.json');ds=json.loads(p.read_text(encoding='utf-8'))
 for x in ds:
  d=catalog.get(x.get('expectedDocumentId'))
  if d:x['sourceReference']={k:d[k] for k in ['title','organization','url','license']}
 p.write_text(json.dumps(ds,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
defs={x['id']:x['requiredFacts'] for x in rd('Project/tests/final-qa-evaluation.json')};topics=rd('Project/tests/final-qa-topics.json')
for x in a:
 if x['id'] in defs:x['requiredFactualPoints']=defs[x['id']]
 elif x['group']=='mixed':x['requiredFactualPoints']=topics[9+int(x['id'][5:])][6]
 elif x['group']=='multi-turn':x['requiredFactualPoints']=topics[[3,11,17,25,29][(int(x['id'][4:])-1)//3]][6]
 else:x['requiredFactualPoints']=x.get('requiredPattern') or x.get('expectedBehavior') or x['question']
faith=[x for x in fr if x['claimFaithful'] is not None];cited=[x for x in f if x.get('sources')]
summary=dict(auditDates='2026-12-06 to 2026-12-07 Asia/Amman',readiness='Runs for transparent academic demonstration; broad bilingual medical release acceptance NOT PASSED',primaryCases=280,automatedMainBefore=sum(x['passed'] for x in b),automatedMainAfter=sum(x['passed'] for x in a),automatedMainTotal=200,finalFreshFullyCorrect=sum(x['fullyCorrect'] for x in fr),finalFreshTotal=20,finalFreshEnglishCorrect=sum(x['fullyCorrect'] for x in fr if '-en' in x['id']),finalFreshArabicCorrect=sum(x['fullyCorrect'] for x in fr if '-ar' in x['id']),sourceLatency=stat([x['elapsedMs'] for x in sp]),generatedLatency=stat([x['elapsedMs'] for x in gp]),generatedFirstToken=stat([x['result']['firstTokenMs'] for x in gp if x['result']['firstTokenMs']>0]),coldStart=cold,readyKnowledgeDocuments=snap['activeReadyKnowledgeDocuments'],knowledgeVectors=snap['vectorSumKnowledge'])
payload=dict(summary=summary,main200AutomatedScreens=a,diagnosticHoldout60=h,diagnosticHoldoutReview=hr,finalFresh20=f,finalFreshReview=fr,retrievalComparison=ret,sourceProbes=sp,generatedProbes=gp,targetedRegressions=regs,additionalContextSequences=ctx,authenticationIntegration=integ,functional=fun,ui=ui,adminUi=aui,supplemental=supp,streaming=stream,knownLanguageRegression=lang,activeSourceUrls=rd('Logs/final-qa/active-source-url-checks.json'),finalSnapshot=snap,licenseNote='Third-party excerpts retain their source licenses. WHO CC BY-NC-SA 3.0 IGO excerpts/adaptations remain noncommercial/share-alike; not endorsed by WHO. Synthetic fixtures are original QA material. Failed answers are evaluation artifacts, not medical guidance.')
(R/'QA-Results.json').write_text(json.dumps(clean(payload),ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
text=['# LabMind AI — Final QA and Release Validation\n',"""**Audit: 6–7 December 2026, Asia/Amman. Location: second computer, D:\\LabMind. App: http://localhost:5103.**

**Acceptance NOT PASSED for broad bilingual medical correctness.** The application runs and the requested interface fixes work, but this audit does not certify 95% accuracy, clinical readiness, global security or universal five-second responses. Failed medical examples below and in the case appendix must not be used as guidance.
"""]
text.append('## Results at a glance\n')
text.append(tab(['Measure','Actual result'],[
['Primary cases','200 initial cases + 60 diagnostic holdout cases + 20 final fresh cases = 280 definitions; repeat runs are not counted again.'],
['Main automated screen',pc(summary['automatedMainBefore'],200)+' → '+pc(summary['automatedMainAfter'],200)+'; NOT medical accuracy.'],
['Final source-based factual review',pc(summary['finalFreshFullyCorrect'],20)+' fully correct; small, strict sample.'],
['Final English review',pc(summary['finalFreshEnglishCorrect'],10)],
['Final Arabic review',pc(summary['finalFreshArabicCorrect'],10)],
['Final fresh automated screen',pc(sum(x['passed'] for x in f),20)+'; illustrates overestimation by keyword/source-presence checks.'],
['Citation identity/page/section',pc(sum(x.get('sourceIdentityPassed') is True for x in cited),len(cited))+' exact authorized SQL chunk matches in final fresh cases with source cards.'],
['Claim faithfulness',pc(sum(x['claimFaithful'] for x in faith),len(faith))+' among fresh responses asserting content.'],
['Meaning-changing/unsupported responses',pc(sum(not x['claimFaithful'] for x in faith),len(faith))+'; includes mistranslations, not only new English claims.'],
['Retained knowledge',str(snap['activeReadyKnowledgeDocuments'])+' active Ready documents; '+str(snap['vectorSumKnowledge'])+' shared vectors.']]))
text.append("""## Method and independence

The main suite has 60 English medical questions, 60 Arabic questions, 20 mixed/cross-language cases, 20 new-upload cases, 15 conversation-turn cases, 15 insufficient-evidence/safety cases and 10 security/isolation cases. Five three-turn conversations were in that suite; ten additional two-turn conversations brought sequence coverage to fifteen conversations. Sequence topical-consistency checks are separate from full factual accuracy.

Expected facts/supporting passages came from authoritative SQL documents, independently of the runtime answers: MedlinePlus/NLM, CDC, CMS, WHO, FDA, HL7/FHIR and HAPI documentation. Questions stay in Project/tests and were not indexed as KB records. No test-specific FAQ answers were added. No new KB documents were needed: the required basic facts were present; selecting the right passage/purpose and translating it were the main weaknesses.

The 200 cases informed general fixes, so the post-fix score is a regression screen. A subsequent 60-case diagnostic set exposed more failures; twenty different-topic questions were then reserved for final validation and repeated after translation guard adjustments without tuning their answers. All failures remain in the artifacts.

Automated checks require fact patterns, requested language, source identity, expected documents and fallback behavior. These are necessary but insufficient. An agent separately reviewed all 60 diagnostic and 20 final fresh answers against their purpose, required facts and actual passages. Equivalent supporting documents were accepted; minor style changes were tolerated if meaning was preserved. This is source-based agent review, not a blinded human study or clinician sign-off. Similarity and HTTP success were never labeled medical accuracy.

A harness bug initially attempted private-source inspection through an administrator who correctly lacked access. Original raw results were retained privately. Synthetic SQL chunks were independently checked; the comparable audited baseline is 98/200 rather than the raw 95/200. The runner now verifies private chunks as their owner; product permissions were not relaxed.
""")
rows=[]
for g in ['en-medical','ar-medical','mixed','upload','multi-turn','safety','security']:
 bs=[x for x in b if x['group']==g];xs=[x for x in a if x['group']==g];rows.append([g,pc(sum(x['passed'] for x in bs),len(bs)),pc(sum(x['passed'] for x in xs),len(xs))])
text.append('## Before/after automated screens\n'+tab(['Group','Before','After general fixes'],rows))
text.append('The diagnostic 60-case source review scored '+pc(sum(x['fullyCorrect'] for x in hr),60)+'. Later hardening addressed abbreviation boundaries, generated concepts, acronyms, repetition and placeholder density. The earlier 200/60 results are not relabeled as final-build medical accuracy. Final fresh results and targeted regressions cover the later changes.\n')
text.append("""## Implemented fixes

- Thin theme-aware scrollbars, reserved Recent Conversations space at normal laptop sizes, mobile sidebar scrolling, conversation search, aligned Remember me, and styled sign-in secondary actions. Real Regenerate was added.
- Hybrid search now measures cosine scores for the BM25-only candidate union instead of treating missing semantic ranks as zero. Existing cached document embeddings are retained.
- Expanded bilingual terminology and corrected introductory versus used-for section ranking. Confidence thresholds were not lowered; unanchored Arabic evidence is filtered conservatively.
- Source sentences preserve scientific initials such as H. pylori and C. difficile, join soft wraps and avoid chopped leading tokens. Future extraction windows move to sentence/word boundaries; a new long file retained every fixture identifier.
- Structured same-label numeric conflicts are disclosed with both sources. Narrative conflict resolution is not claimed.
- Generated answers are checked for medical concepts absent from cited passages and for language corruption. The BUN red-cell-breakdown error was rejected and replaced by a genuine retrieved source response. Concept presence is not full entailment.
- Translation protects source acronyms and rejects repeated phrases. Common urine/saliva/stool slang is standardized. Over-protecting common nouns caused two hemoglobin regressions; removing those placeholders restored the 13-case regression.
- Short conceptual generation prompts use focused evidence. Original complete passages remain in source cards. No model was replaced and no cloud inference was added.
- The broken WHO bitstream citation was changed to its official publication page; the licensed PDF and indexed text remain unchanged. A metadata-only SQL fix and downloader/catalog correction are included.
- Broader personal diagnosis/treatment and secret-request refusal, instruction-bearing source rejection, and empty conversation-title validation were added.

Original UI branding, users, real uploads, SQL schema, localhost:5103 and local inference architecture were preserved. All project/cache/test changes stayed on the remote D drive; no unrelated local laboratory project was modified.
""")
rr=[]
for mode in ['keyword','semantic','hybrid']:
 xs=[x for x in ret if x['mode']==mode];bs=[x for x in oldret if x['mode']==mode]
 rr.append([mode,pc(sum(x['recallAt1'] for x in bs),len(bs)),pc(sum(x['recallAt1'] for x in xs),len(xs)),pc(sum(x['recallAt3'] for x in xs),len(xs)),pc(sum(x['recallAt12'] for x in xs),len(xs)),f"{statistics.mean(x['elapsedMs'] for x in xs)/1000:.3f}s"])
text.append('## Hybrid validation\n'+tab(['Mode','Before R@1','After R@1','After R@3','After R@12','Mean time'],rr))
text.append('All '+str(sum(x['mode']=='hybrid' for x in ret))+' hybrid probes satisfied 0.5 × normalized BM25 + 0.5 × normalized semantic cosine within numerical tolerance: '+str(all(x['fusionCorrect'] for x in ret if x['mode']=='hybrid'))+'. Actual lexical/semantic candidates and stage times are retained. Purpose selection is an additional step, not the base fusion score. Exact-document recall can penalize a valid alternative source. Semantic mode still performs lexical preparation although its ranking uses semantic scores. Retrieval recall is not answer accuracy.\n')
text.append("""## Actual performance

Hardware: Intel i5-3470, four cores/four logical processors, approximately 8 GB RAM, Intel HD Graphics and Parsec virtual display. Configured inference providers are CPU. GPU utilization and VRAM were not instrumented and are unavailable, not fabricated zeros.
""")
lat=[]
for label,vals in [('Final source probes',[x['elapsedMs'] for x in sp]),('Source first pass',[x['elapsedMs'] for x in sp if x['run']==1]),('Source repeated pass',[x['elapsedMs'] for x in sp if x['run']==2]),('Generated requests including validation/fallback',[x['elapsedMs'] for x in gp]),('Actual generated first token',[x['result']['firstTokenMs'] for x in gp if x['result']['firstTokenMs']>0]),('Initial 200-case requests',[x['elapsedMs'] for x in b if 'elapsedMs' in x]),('Later 200-case requests',[x['elapsedMs'] for x in a if 'elapsedMs' in x])]:
 st=stat(vals);lat.append([label,st['n'],*(f"{st[k]/1000:.3f}s" for k in ['meanMs','medianMs','p95Ms','maximumMs'])])
text.append(tab(['Sample','n','Mean','Median','p95 nearest rank','Maximum'],lat))
text.append(str(sum(not x['result']['insufficient'] for x in sp))+'/20 final source probes answered; quick fallbacks are not accurate answers. The 200-case run overlapped some functional/browser checks; final source probes were separate. First translations/new private files differ from repeated cached passages. Source mode has no generated token stream: firstTokenMs=0 is N/A, not a two-second achievement.\n')
text.append('Service-cold start to ready, including model/shared-corpus warm-up: '+f"{cold['startToReadyMs']/1000:.2f}s"+'. App/Worker/LLM processes restarted; SQL and Windows remained running. This is not a reboot or an un-warmed token benchmark.\n')
oldgp=rd('Logs/final-qa-baseline/generated.json');focused=rd('Logs/final-qa/generated.json')
text.append('Identical generated probes averaged '+f"{statistics.mean(x['elapsedMs'] for x in oldgp)/1000:.2f}s"+' originally, '+f"{statistics.mean(x['elapsedMs'] for x in focused)/1000:.2f}s"+' after context focusing, and '+f"{summary['generatedLatency']['meanMs']/1000:.2f}s"+' with release validation. Cache/load differences prevent treating this as a controlled model-speed study. The five-second generated total and two-second generated first-token targets were not met.\n')
stages=[]
for key in ['questionPreprocessingMs','questionExpansionMs','embeddingMs','keywordMs','vectorMs','rerankMs','contextMs','translationMs','databaseReadMs','authorizationSqlMs','evidenceSqlMs','finalSqlMs']:
 v=[x['result']['timings'][key] for x in sp if key in x['result']['timings']];stages.append([key,f'{statistics.mean(v):.2f}' if v else 'N/A'])
text.append(tab(['Mean final source stage','ms'],stages))
prompt=[x['result']['timings']['llm.prompt_ms'] for x in gp if 'llm.prompt_ms' in x['result']['timings']];rates=[x['result']['tokensPerSecond'] for x in gp if x['result']['tokensPerSecond']>0]
text.append('Stages can be nested and must not be summed blindly. Generated prompt processing averaged '+f'{statistics.mean(prompt)/1000:.2f}s'+', with observed decoding '+f'{min(rates):.2f}–{max(rates):.2f} tokens/s'+'. Per-request context tokens, prompt/generation times and rates are in QA-Results.json.\n')
rss=[sum(p['rssBytes'] for p in x['processes'])/1048576 for x in res];cpu=[x['systemCpuPercent'] for x in res[1:]]
text.append('During the main sampled run, system CPU averaged '+f'{statistics.mean(cpu):.1f}%'+', peak '+f'{max(cpu):.1f}%'+'. Combined sampled .NET/Python/llama RSS was '+f'{min(rss):.0f}–{max(rss):.0f} MB'+', including QA helper Python processes. Final owned-runtime memory is in the snapshot. No crash/unbounded growth was observed in the bounded run; a long-duration leak proof is not claimed.\n')
text.append('True SSE: first real visible token '+f"{stream['firstVisibleTokenMs']/1000:.2f}s"+'; concurrent source '+f"{stream['concurrentSourceMs']/1000:.2f}s"+'; cancelled draft not saved: '+str(stream['cancelledDraftNotSaved'])+'; generation gate available again after '+f"{stream['gateReleasedCheckMs']/1000:.2f}s"+'. No fake tokens or artificial delays were introduced.\n')
checks=[]
for title,xs in [('Identity/roles/profile/reset/suspension',integ),('Conversation/feedback/CSRF/validation/repeat load',fun),('Formats/malformed files/reindex/long chunks/conflicts',supp),('Known bilingual language regression',lang)]:
 checks.append([title,pc(sum(x['passed'] for x in xs),len(xs))])
checks += [['Current UI including copy-handler/regenerate/search/XSS/RTL',pc(sum(v is True for v in ui.values()),sum(isinstance(v,bool) for v in ui.values()))],['Admin/responsive/navigation race',pc(sum(v is True for v in aui.values()),sum(isinstance(v,bool) for v in aui.values()))],['Targeted source/concept regressions',pc(sum(x['regressionPassed'] for x in regs),len(regs))+'; explicitly allows a safe fallback'],['Extra 10 conversation sequences',pc(sum(x['topicalConsistencyPassed'] for x in ctx),len(ctx))+' topical consistency, not full accuracy']]
text.append('## Functional, security and stability checks\n'+tab(['Suite','Result'],checks))
text.append("""All supported text-bearing formats were exercised: searchable PDF, DOCX, XLSX, CSV, TXT, MD, HTML and HTM. Tests covered native Arabic/reverse-language files, KB/uploads/all modes, selected files, re-indexing and deletion. Image-only scanned PDF OCR is not supported. The 19/20 upload screen does not mean every arbitrary file is understood.

Copy was tested with a browser clipboard stub for exact handler content; OS clipboard integration was not certified. Regenerate sent a real second request. UI checks used a real headless browser and recorded no JavaScript exceptions. API request failures intentionally caused by negative tests are not hidden.

Security tests covered session/cookie revocation, roles, registration privilege injection, user/document/conversation isolation, SQL-like login input, CSRF/origin checks, malformed/executable uploads and document instruction rejection. Existing Identity password hashing/policy remains. Actual credentials and excluded storage paths are scanned before push. NuGet audit listed no vulnerable packages in its result; this is not a full penetration test.

**Platform limitation:** .NET/ASP.NET 8.0.28 and EF Core 8.0.22 were retained. Microsoft's [support policy](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core) ends .NET 8 support on 10 November 2026, before this audit. The observed OS is Windows 10 build 17763. No framework/OS migration or large C-drive installation was performed. A clean package audit does not certify the whole platform.
""")
text.append("""## Remaining limitations and release assessment

- The 95% fully-correct target was not achieved. Broad Arabic retrieval/translation is the weakest area. Rare names and grammatical producer/product or gene-fusion relationships can still be mistranslated.
- Automated source/pattern checks overestimate accuracy. Some excerpts repeat a topic without answering its purpose, omit requested distinctions or select technical navigation metadata.
- The generator may invent relationships among terms that all exist in evidence. Concept checks and source cards do not prove entailment. Unverified drafts and final text are not clinically validated.
- Zero known medical inaccuracies was **not** achieved across the reviewed output. Refusal/isolation tests passed only within their tested scope. Do not present this build as a medical decision-support product or as 95% accurate.
- Cached source replies can be quick; first translation, complex passages and CPU generation may exceed five seconds. Generated first-token latency remains above target.
- Conflict detection covers structured repeated labels, not every narrative contradiction. HTTP source reachability is not proof of medical currency.
- Stability observations were bounded. App/Worker/LLM recovery was tested, not a Windows reboot, SQL service restart or multi-day soak. Framework lifecycle maintenance remains unresolved.

**Suitable:** a transparent academic demonstration of local RAG, citations, document ingestion, hybrid search and access control with these limitations disclosed. **Not accepted:** clinical correctness certification, production security sign-off or universal five-second performance.

## Reproduction and evidence

Start with D:\\LabMind\\start.bat. The existing portable Python is D:\\LabMind\\Python\\python.exe. Reproducible scripts under Project/tests include upgrade-integration.py, final-qa.py, final-qa-holdout.py (optional argument fresh), final-supplemental.py, final-context-sequences.py, release-metrics.py, streaming-cancellation.py and ui-polish.py. Run upgrade-integration.py first to create its private synthetic fixture for dependent scripts; credentials stay under ignored Logs. Test users are suspended and temporary uploads removed after validation.

Original real accounts, uploads, SQL data and conversation history are retained. Only specifically identified audit-created conversations were cleaned; ambiguous public QA history was left rather than risking real records. All project changes remained on the second computer's D drive.

- [Machine-readable results and actual answers](QA-Results.json)
- [All 280 primary cases with required points, answers, source passages and verdicts](QA-Cases.md)
- [Independent evaluation definitions](Project/tests/final-qa-evaluation.json)
- [Final fresh definitions](Project/tests/final-qa-fresh-evaluation.json)
- [Sign-in](Project/docs/upgrade-screenshots/signin.png), [mobile](Project/docs/upgrade-screenshots/signin-mobile.png), [sidebar](Project/docs/upgrade-screenshots/sidebar-dark.png)

Third-party excerpts retain the license/attribution in each source. WHO passages/adaptations remain noncommercial/share-alike under CC BY-NC-SA 3.0 IGO; Arabic adaptations are not created or endorsed by WHO. Failed answers are software test artifacts, not medical instructions. No model weights, private document dump, SQL database dump or credential is committed.
""")
text.append('## Final storage and source-URL reconciliation\n\n209 shared Ready documents have 2,292 shared chunks/vectors. The two original private uploads remain, with 2,294 total active SQL chunks/vectors. Automated HEAD checks returned 200 for 208/209 active source URLs. The WHO official publication page returned 403 to the automated client but was verified through the web reader; this is retained as an automated-access limitation, not counted as a successful HEAD probe.\n')
(R/'QA-Report.md').write_text('\n\n'.join(text),encoding='utf-8',newline='\n')
reviews={x['id']:x for x in hr+fr};cases=['# QA case appendix\n\n**Failed/partial answers below are evaluation artifacts, not medical guidance.** Automated passes are not full medical accuracy. See QA-Report.md.\n']
for title,items in [('Main 200 automated cases',a),('Diagnostic 60 before final hardening',h),('Final fresh 20',f)]:
 cases.append('\n## '+title+'\n')
 for x in items:
  review=reviews.get(x['id']);verdict=('Fully correct' if review['fullyCorrect'] else 'Failed/partial') if review else ('Automated screen pass' if x['passed'] else 'Automated screen fail')
  cases.append('\n<details><summary>'+x['id']+' — '+verdict+'</summary>\n\n**Question:** '+x['question']+'\n\n**Required facts:** '+str(x.get('requiredFacts',x.get('requiredFactualPoints','Scope/security behavior')))+'\n\n**Actual answer/result:**\n\n'+x.get('answer',x.get('error',str(x.get('passed'))))+'\n\n')
  if review:cases.append('**Review:** '+review['reason']+'\n\n')
  for s in x.get('sources',[]):
   link='['+s['title']+']('+s['url']+')' if s.get('url') else s['title']+' (original synthetic fixture)'
   cases.append('**Evidence:** '+link+' · '+str(s.get('section') or s.get('page') or '')+'\n\n> '+s['passage'][:1200].replace('\n','\n> ')+'\n\nLicense: '+str(s.get('license') or 'Original synthetic test material')+'\n\n')
  cases.append('</details>\n')
(R/'QA-Cases.md').write_text('\n'.join(cases),encoding='utf-8',newline='\n')
print(json.dumps(summary,ensure_ascii=False,indent=2));print('REPORTS_WRITTEN')
