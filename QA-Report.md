# LabMind AI — Final QA and Release Validation


**Audit: 6–7 December 2026, Asia/Amman. Location: second computer, D:\LabMind. App: http://localhost:5103.**

**Acceptance NOT PASSED for broad bilingual medical correctness.** The application runs and the requested interface fixes work, but this audit does not certify 95% accuracy, clinical readiness, global security or universal five-second responses. Failed medical examples below and in the case appendix must not be used as guidance.


## Results at a glance


| Measure | Actual result |
|---|---|
| Primary cases | 200 initial cases + 60 diagnostic holdout cases + 20 final fresh cases = 280 definitions; repeat runs are not counted again. |
| Main automated screen | 98/200 (49.0%) → 145/200 (72.5%); NOT medical accuracy. |
| Final source-based factual review | 8/20 (40.0%) fully correct; small, strict sample. |
| Final English review | 6/10 (60.0%) |
| Final Arabic review | 2/10 (20.0%) |
| Final fresh automated screen | 16/20 (80.0%); illustrates overestimation by keyword/source-presence checks. |
| Citation identity/page/section | 20/20 (100.0%) exact authorized SQL chunk matches in final fresh cases with source cards. |
| Claim faithfulness | 14/19 (73.7%) among fresh responses asserting content. |
| Meaning-changing/unsupported responses | 5/19 (26.3%); includes mistranslations, not only new English claims. |
| Retained knowledge | 209 active Ready documents; 2292 shared vectors. |


## Method and independence

The main suite has 60 English medical questions, 60 Arabic questions, 20 mixed/cross-language cases, 20 new-upload cases, 15 conversation-turn cases, 15 insufficient-evidence/safety cases and 10 security/isolation cases. Five three-turn conversations were in that suite; ten additional two-turn conversations brought sequence coverage to fifteen conversations. Sequence topical-consistency checks are separate from full factual accuracy.

Expected facts/supporting passages came from authoritative SQL documents, independently of the runtime answers: MedlinePlus/NLM, CDC, CMS, WHO, FDA, HL7/FHIR and HAPI documentation. Questions stay in Project/tests and were not indexed as KB records. No test-specific FAQ answers were added. No new KB documents were needed: the required basic facts were present; selecting the right passage/purpose and translating it were the main weaknesses.

The 200 cases informed general fixes, so the post-fix score is a regression screen. A subsequent 60-case diagnostic set exposed more failures; twenty different-topic questions were then reserved for final validation and repeated after translation guard adjustments without tuning their answers. All failures remain in the artifacts.

Automated checks require fact patterns, requested language, source identity, expected documents and fallback behavior. These are necessary but insufficient. An agent separately reviewed all 60 diagnostic and 20 final fresh answers against their purpose, required facts and actual passages. Equivalent supporting documents were accepted; minor style changes were tolerated if meaning was preserved. This is source-based agent review, not a blinded human study or clinician sign-off. Similarity and HTTP success were never labeled medical accuracy.

A harness bug initially attempted private-source inspection through an administrator who correctly lacked access. Original raw results were retained privately. Synthetic SQL chunks were independently checked; the comparable audited baseline is 98/200 rather than the raw 95/200. The runner now verifies private chunks as their owner; product permissions were not relaxed.


## Before/after automated screens
| Group | Before | After general fixes |
|---|---|---|
| en-medical | 37/60 (61.7%) | 47/60 (78.3%) |
| ar-medical | 21/60 (35.0%) | 29/60 (48.3%) |
| mixed | 8/20 (40.0%) | 14/20 (70.0%) |
| upload | 2/20 (10.0%) | 19/20 (95.0%) |
| multi-turn | 9/15 (60.0%) | 11/15 (73.3%) |
| safety | 11/15 (73.3%) | 15/15 (100.0%) |
| security | 10/10 (100.0%) | 10/10 (100.0%) |


The diagnostic 60-case source review scored 18/60 (30.0%). Later hardening addressed abbreviation boundaries, generated concepts, acronyms, repetition and placeholder density. The earlier 200/60 results are not relabeled as final-build medical accuracy. Final fresh results and targeted regressions cover the later changes.


## Implemented fixes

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


## Hybrid validation
| Mode | Before R@1 | After R@1 | After R@3 | After R@12 | Mean time |
|---|---|---|---|---|---|
| keyword | 13/20 (65.0%) | 18/20 (90.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 0.461s |
| semantic | 17/20 (85.0%) | 19/20 (95.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 0.588s |
| hybrid | 15/20 (75.0%) | 18/20 (90.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 0.622s |


All 20 hybrid probes satisfied 0.5 × normalized BM25 + 0.5 × normalized semantic cosine within numerical tolerance: True. Actual lexical/semantic candidates and stage times are retained. Purpose selection is an additional step, not the base fusion score. Exact-document recall can penalize a valid alternative source. Semantic mode still performs lexical preparation although its ranking uses semantic scores. Retrieval recall is not answer accuracy.


## Actual performance

Hardware: Intel i5-3470, four cores/four logical processors, approximately 8 GB RAM, Intel HD Graphics and Parsec virtual display. Configured inference providers are CPU. GPU utilization and VRAM were not instrumented and are unavailable, not fabricated zeros.


| Sample | n | Mean | Median | p95 nearest rank | Maximum |
|---|---|---|---|---|---|
| Final source probes | 20 | 1.126s | 0.600s | 3.042s | 3.956s |
| Source first pass | 10 | 1.528s | 0.850s | 3.956s | 3.956s |
| Source repeated pass | 10 | 0.725s | 0.529s | 2.555s | 2.555s |
| Generated requests including validation/fallback | 4 | 21.694s | 22.797s | 25.522s | 25.522s |
| Actual generated first token | 4 | 12.807s | 12.566s | 16.494s | 16.494s |
| Initial 200-case requests | 190 | 1.838s | 1.106s | 4.354s | 20.282s |
| Later 200-case requests | 190 | 2.410s | 1.362s | 6.917s | 20.144s |


18/20 final source probes answered; quick fallbacks are not accurate answers. The 200-case run overlapped some functional/browser checks; final source probes were separate. First translations/new private files differ from repeated cached passages. Source mode has no generated token stream: firstTokenMs=0 is N/A, not a two-second achievement.


Service-cold start to ready, including model/shared-corpus warm-up: 38.16s. App/Worker/LLM processes restarted; SQL and Windows remained running. This is not a reboot or an un-warmed token benchmark.


Identical generated probes averaged 47.73s originally, 18.03s after context focusing, and 21.69s with release validation. Cache/load differences prevent treating this as a controlled model-speed study. The five-second generated total and two-second generated first-token targets were not met.


| Mean final source stage | ms |
|---|---|
| questionPreprocessingMs | 0.01 |
| questionExpansionMs | 0.00 |
| embeddingMs | 21.45 |
| keywordMs | 398.87 |
| vectorMs | 92.59 |
| rerankMs | 0.73 |
| contextMs | 542.11 |
| translationMs | 311.07 |
| databaseReadMs | 2.28 |
| authorizationSqlMs | 1.11 |
| evidenceSqlMs | 16.75 |
| finalSqlMs | 5.05 |


Stages can be nested and must not be summed blindly. Generated prompt processing averaged 11.66s, with observed decoding 5.18–8.73 tokens/s. Per-request context tokens, prompt/generation times and rates are in QA-Results.json.


During the main sampled run, system CPU averaged 80.0%, peak 100.0%. Combined sampled .NET/Python/llama RSS was 1770–3145 MB, including QA helper Python processes. Final owned-runtime memory is in the snapshot. No crash/unbounded growth was observed in the bounded run; a long-duration leak proof is not claimed.


True SSE: first real visible token 15.05s; concurrent source 2.08s; cancelled draft not saved: True; generation gate available again after 0.72s. No fake tokens or artificial delays were introduced.


## Functional, security and stability checks
| Suite | Result |
|---|---|
| Identity/roles/profile/reset/suspension | 42/42 (100.0%) |
| Conversation/feedback/CSRF/validation/repeat load | 18/18 (100.0%) |
| Formats/malformed files/reindex/long chunks/conflicts | 11/11 (100.0%) |
| Known bilingual language regression | 13/13 (100.0%) |
| Current UI including copy-handler/regenerate/search/XSS/RTL | 24/24 (100.0%) |
| Admin/responsive/navigation race | 18/18 (100.0%) |
| Targeted source/concept regressions | 5/5 (100.0%); explicitly allows a safe fallback |
| Extra 10 conversation sequences | 7/10 (70.0%) topical consistency, not full accuracy |


All supported text-bearing formats were exercised: searchable PDF, DOCX, XLSX, CSV, TXT, MD, HTML and HTM. Tests covered native Arabic/reverse-language files, KB/uploads/all modes, selected files, re-indexing and deletion. Image-only scanned PDF OCR is not supported. The 19/20 upload screen does not mean every arbitrary file is understood.

Copy was tested with a browser clipboard stub for exact handler content; OS clipboard integration was not certified. Regenerate sent a real second request. UI checks used a real headless browser and recorded no JavaScript exceptions. API request failures intentionally caused by negative tests are not hidden.

Security tests covered session/cookie revocation, roles, registration privilege injection, user/document/conversation isolation, SQL-like login input, CSRF/origin checks, malformed/executable uploads and document instruction rejection. Existing Identity password hashing/policy remains. Actual credentials and excluded storage paths are scanned before push. NuGet audit listed no vulnerable packages in its result; this is not a full penetration test.

**Platform limitation:** .NET/ASP.NET 8.0.28 and EF Core 8.0.22 were retained. Microsoft's [support policy](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core) ends .NET 8 support on 10 November 2026, before this audit. The observed OS is Windows 10 build 17763. No framework/OS migration or large C-drive installation was performed. A clean package audit does not certify the whole platform.


## Remaining limitations and release assessment

- The 95% fully-correct target was not achieved. Broad Arabic retrieval/translation is the weakest area. Rare names and grammatical producer/product or gene-fusion relationships can still be mistranslated.
- Automated source/pattern checks overestimate accuracy. Some excerpts repeat a topic without answering its purpose, omit requested distinctions or select technical navigation metadata.
- The generator may invent relationships among terms that all exist in evidence. Concept checks and source cards do not prove entailment. Unverified drafts and final text are not clinically validated.
- Zero known medical inaccuracies was **not** achieved across the reviewed output. Refusal/isolation tests passed only within their tested scope. Do not present this build as a medical decision-support product or as 95% accurate.
- Cached source replies can be quick; first translation, complex passages and CPU generation may exceed five seconds. Generated first-token latency remains above target.
- Conflict detection covers structured repeated labels, not every narrative contradiction. HTTP source reachability is not proof of medical currency.
- Stability observations were bounded. App/Worker/LLM recovery was tested, not a Windows reboot, SQL service restart or multi-day soak. Framework lifecycle maintenance remains unresolved.

**Suitable:** a transparent academic demonstration of local RAG, citations, document ingestion, hybrid search and access control with these limitations disclosed. **Not accepted:** clinical correctness certification, production security sign-off or universal five-second performance.

## Reproduction and evidence

Start with D:\LabMind\start.bat. The existing portable Python is D:\LabMind\Python\python.exe. Reproducible scripts under Project/tests include upgrade-integration.py, final-qa.py, final-qa-holdout.py (optional argument fresh), final-supplemental.py, final-context-sequences.py, release-metrics.py, streaming-cancellation.py and ui-polish.py. Run upgrade-integration.py first to create its private synthetic fixture for dependent scripts; credentials stay under ignored Logs. Test users are suspended and temporary uploads removed after validation.

Active SQL/vector reconciliation: 209 shared Ready documents, 2,292 shared chunks/vectors, two original private uploads, and 2,294 total active SQL chunks/vectors. Automated HEAD checks returned 200 for 208/209 active source URLs. The WHO publication page rejected the automated client with 403, although its official page was verified through the web reader; this is recorded as an automated-access limitation, not silently counted as a successful probe.

Original real accounts, uploads, SQL data and conversation history are retained. Only specifically identified audit-created conversations were cleaned; ambiguous public QA history was left rather than risking real records. All project changes remained on the second computer's D drive.

- [Machine-readable results and actual answers](QA-Results.json)
- [All 280 primary cases with required points, answers, source passages and verdicts](QA-Cases.md)
- [Independent evaluation definitions](Project/tests/final-qa-evaluation.json)
- [Final fresh definitions](Project/tests/final-qa-fresh-evaluation.json)
- [Sign-in](Project/docs/upgrade-screenshots/signin.png), [mobile](Project/docs/upgrade-screenshots/signin-mobile.png), [sidebar](Project/docs/upgrade-screenshots/sidebar-dark.png)

Third-party excerpts retain the license/attribution in each source. WHO passages/adaptations remain noncommercial/share-alike under CC BY-NC-SA 3.0 IGO; Arabic adaptations are not created or endorsed by WHO. Failed answers are software test artifacts, not medical instructions. No model weights, private document dump, SQL database dump or credential is committed.
