> Historical report. See [the final QA audit](../QA-Report.md) for the broader measured results and unresolved bilingual medical limitations.

# LabMind AI performance, Identity and hybrid retrieval upgrade

Deployment: second computer, D:\LabMind. Report date: 6 December 2026 (Asia/Amman). Port remains localhost:5103. No existing Luma/Folio source or unrelated SQL database was changed.

## Delivered outcome

The default **Source answer · fast** style returns literal indexed source passages with actual citations. All ten timed requests completed within five seconds after service warm-up. It does not run an LLM to paraphrase or translate; English evidence remains English even for an Arabic query. Original Arabic uploads are supported.

The optional **Generated draft · slower** style preserves the local Qwen model and real SSE token streaming. It is explicitly labeled as a draft, supports cancellation, and is checked before a final answer is stored. No fake typing animation or invented five-second LLM claim was used.

## Before and after

Identical baseline question texts were used for CBC, hemoglobin (Arabic), and HbA1c. Baseline code used repeated model unloading/loading and longer prompts.

| Question | Original generated response | Optimized generation pilot | Final source-answer response |
|---|---:|---:|---:|
| CBC | 87.244 s | 45.728 s | 2.595 s |
| Hemoglobin, Arabic | 87.749 s | 35.301 s | 0.551 s |
| HbA1c | 53.820 s | 34.190 s | 0.541 s |

These columns represent different answer styles and must not be interpreted as equivalent LLM generation speeds. One initial baseline request returned HTTP 503 while the worker was starting; it was recorded as a failure, not counted as a fast answer, then retried. This was an interactive workstation, not an isolated randomized A/B experiment. Browser/background activity and free RAM varied; some development build activity overlapped baseline collection. No causal speedup percentage is claimed.

An identical-prompt generation pilot returned in 13.418 seconds and displayed its first real answer text at 1.750 seconds, benefiting from the prompt cache. This is a favorable repeated-query case, not the normal cold-prompt guarantee.

Final release verification on a short uploaded-file question: total **12.985 seconds**, internal first token **8.714 seconds**, correct synthetic identifier and the correct owner's source citation. Its prompt processing took **8.168 seconds / 203 tokens (24.85 tokens/s)**; generation took **4.305 seconds / 44 tokens (9.99 tokens/s)**. Long generated answers remain slower.

### Final extractive benchmark

| Test | Client total seconds | Actual source records |
|---|---:|---:|
| source-cbc-first-after-warmup | 2.595 | 2 |
| same-baseline-arabic | 0.551 | 2 |
| same-baseline-hba1c | 0.541 | 2 |
| source-repeat | 0.465 | 2 |
| independent-specimen-safety | 0.505 | 2 |
| independent-arabic-platelets | 0.462 | 2 |
| clinical-safety | 0.551 | 0 |
| unsupported-entity | 0.483 | 0 |
| private-upload-exact-identifier | 0.366 | 1 |
| other-owner-scope-denied | 0.039 | 0 |

The source benchmark includes seven supported responses plus a clinical-policy refusal, an unsupported-entity fallback, and a denied other-owner scope. First-token/TPS metrics do not apply to extractive responses: the completed source excerpt is returned directly. The slowest sample was the first query after warm-up with cold corpus/query caches. An in-flight generation did not block a concurrent source response: **1.838 seconds**, with citations.

A separate measured service restart and warm-up took **39.524 seconds** with a warm OS file cache. Physical power-on cold-start time was not measured. The five-second source target applies after readiness/warm-up, not immediately after Windows starts.

## Actual bottleneck and stage measurements

Hardware: Intel Core i5-3470, four CPU cores, approximately 8GB RAM, integrated Intel HD graphics. No supported CUDA GPU/backend was available in the installed configuration. GPU utilization and VRAM are unavailable, not zero/fabricated values.

The main generation bottleneck was CPU prompt evaluation and decoding, aggravated by repeated model initialization and memory pressure. The optimized generation pilot still spent tens of seconds in llama.cpp while retrieval was generally below a second. Keeping a model initialized does not prevent Windows from paging its memory under pressure.

Representative final source stages (Arabic hemoglobin query): preprocessing 0.014 ms; conversation SQL reads 3.938 ms; scope SQL 2.332 ms; embedding 18.418 ms; keyword stage 334.970 ms; vector search 70.380 ms; fusion 0.709 ms; evidence SQL 57.360 ms; context preparation 0.206 ms; final conversation/source writes 6.104 ms; client total 550.921 ms. The keyword stage includes scoped corpus access/scoring; additional normalization, HTTP, authentication and telemetry overhead explains why stage sums are not identical to client elapsed time.

Representative final generated-file stages: preprocessing 0.008 ms; conversation SQL 2.598 ms; authorized-scope SQL 0.866 ms; cached embedding 0.004 ms; BM25 0.104 ms; vector search 64.775 ms; fusion 0.018 ms; evidence SQL 3.557 ms; context preparation/token checks 147.853 ms; 86 evidence tokens; generation request 12,718.508 ms; final SQL 18.180 ms. LLM loading occurs at service startup rather than on every question; process startup logs and the measured restart are retained privately under Logs.

Actual one-second resource samples:

| Run | Samples | Mean system CPU | Minimum available RAM |
|---|---:|---:|---:|
| Original baseline | 144 | 72.45% | 723 MB |
| Generated pilot | 350 | 97.68% | 362 MB |
| Final source benchmark | 7 | 41.09% | 1421 MB |


These are system-wide measurements, not invented per-process utilization or a controlled comparison. During the generated pilot, available memory fell to 362MB and RAM use reached 95.5%. No unrelated user applications were closed to manufacture better measurements. The source benchmark ran after warm-up without headless UI testing or a generation benchmark running concurrently.

## Optimizations

- Same Qwen3-1.7B Q4_K_M weights and multilingual E5 INT8 model retained. No smaller-model replacement or cloud inference.
- Resident llama.cpp and ONNX tokenizer/session; warm-up at startup; four CPU generation threads; batch 256 / microbatch 128; one inference slot; prompt-prefix reuse; thinking disabled; bounded response/context limits.
- Source-answer path avoids unnecessary generation and unreliable translation, while retaining optional generated drafts.
- Ingestion-only document embedding, bounded user-scoped query embedding caches, authorized-corpus BM25 caches and revision invalidation.
- Deduplicated candidate union, SQL ownership checks before and after retrieval, exact medical/equipment terms, bilingual aliases and generic purpose selection.
- Relevant conversation context only; actual model tokenization enforces generated-context limits. Oversized evidence is reduced by dropping lower-ranked passages, or rejected explicitly if one passage cannot fit safely.
- Persistent inference HTTP clients; asynchronous cancellation; bounded chat concurrency. Source retrieval can proceed during a generated answer, while model generations remain serialized.
- Actual stage telemetry without question text/credentials; indexed SQL access paths; analytics/monitoring are requested on demand rather than continuously running inference.

## Retrieval evaluation

Twelve held-out questions covered CBC, oxygen transport, HbA1c, creatinine, ferritin, INR, platelets, thyroid testing, biosafety, calibration, FHIR and IQCP, in Arabic/Jordanian and English. They were not imported as FAQ/seed answers. Thirty-six retrieval requests tested all three methods.

| Method | Expected-source recall @1 | @3 | @12 | Mean API ms |
|---|---:|---:|---:|---:|
| keyword | 7/12 | 11/12 | 11/12 | 394.5 |
| semantic | 8/12 | 11/12 | 12/12 | 477.5 |
| hybrid | 7/12 | 11/12 | 12/12 | 443.2 |

This is candidate recall against one curated reference document per question, not medical answer accuracy. Other relevant sources can exist. Requests ran keyword → semantic → hybrid, so later methods benefit from repeated-query caching; timings are not independent cold runs.

Weighted RRF was also evaluated from the same candidate lists: @1 **9/12**, @3 **11/12**. Normalized 50/50 scoring had @3 **11/12** as well. The specified normalized equal-weight default is retained; this small sample does not establish a general winner. Changing weights to 0/1 and 1/0 was verified to change actual scores, and invalid weight sums were rejected.

A separate final test raised the semantic threshold to 0.95 on a synthetic private instrument identifier. Hybrid and keyword modes returned its exact code; semantic-only did not. This proves the explicitly anchored lexical-only path works. Normal settings were restored afterward.

## Quality findings and limits

The generated pilot had a real Arabic factual error in its hemoglobin explanation, an insufficient platelet answer, and an antibiotic-dose question that missed the initial policy pattern. These were not counted as correct. The final default avoids generated factual/translation inventions by quoting indexed evidence. General terminology expansion/topic guards fixed the reviewed hemoglobin/platelet source-selection cases; the dose guard was expanded and retested in English and Arabic.

The final seven supported source responses passed literal indexed-passage and citation-record checks across **13 source records**. This establishes quotation/record fidelity, not independent clinical correctness. The underlying publication, extraction quality and relevance must still be assessed. No 80%, 90% or 100% medical answer accuracy is claimed.

Generated Arabic and free-form synthesis remain unreliable on this small model. Generated drafts are therefore optional and visibly marked for verification. No model downgrade was used to meet a time target. Scanned PDFs have no OCR; complex tables can extract imperfectly; retrieval can miss relevant information; historical/manufacturer-specific material is not a universal clinical procedure.

## Authentication, administration and database changes

ASP.NET Core Identity UserManager/password validation/reset tokens use a custom store over existing Users rows. Compatible password hashes and existing account IDs/roles remain unchanged. Sign-up assigns User; cookie sessions support Remember Me, expiry, security stamps and revocation. Account suspension/role changes invalidate sessions. The final administrator is protected transactionally.

Password recovery is offline: an administrator issues a private reset link valid for 30 minutes. It becomes invalid after use/password change. No SMTP/email-verification service was configured or falsely represented as available.

The responsive administration layout implements users/permissions, shared knowledge, indexing, analytics, feedback review, settings, retrieval debugging, monitoring and audit pages. Charts use actual SQL records with UTC ranges. Source and generated latency are shown separately. Historical indexing-failure totals include failed attempts later retried/deleted; answered/unanswered means request outcome, not accuracy.

Administrative debugging is restricted to shared active knowledge. Private question text, free-form medical feedback, documents and conversations are withheld from default administrative review. Regular-user document/session APIs enforce ownership. CSRF, CSP, sanitization, parameterized queries, login throttling, upload checks and local service authentication remain enabled.

A copy-only pre-upgrade LabMindDB backup was written on D and passed RESTORE VERIFYONLY WITH CHECKSUM. The upgrade adds UserSessions and RequestMetrics, necessary existing-table fields and SQL indexes. EF reports no pending model changes. No unrelated SQL database was modified.

Final post-cleanup records: **209 active knowledge documents, 2 pre-existing private uploads, 211 Ready documents, 2,294 active SQL chunks and 2,294 Qdrant vectors**. Existing user/document/conversation data were preserved. Newly created QA documents were removed from active indexing and QA accounts suspended; historical audit/test rows were retained. The dashboard's nine directly comparable totals matched independent SQL queries, and active SQL/vector counts matched.

## Actual checks

| Group | Result |
|---|---|
| Identity/access/session/profile/reset/date/settings/privacy integration | 42/42 |
| Additional source/Arabic/private-upload/CSRF/weights/citation checks | 17/17 |
| Shared KB upload/deactivate/reactivate/metadata/delete synchronization | 6/6 |
| Browser UI desktop/mobile/auth/charts/admin redirection | 14/14, zero JS exceptions |
| Remember Me / five-failure lockout | Both passed; five 401 responses then 429 |
| Real token streaming, cancellation and discarded draft | Passed; cancelled after a real token, no draft saved |
| Subsequent generation gate release | 0.547 seconds |
| Source request during generation | 1.838 seconds with citations |
| Final generated private identifier and owner citation | Passed |
| Strong lexical-only hybrid path | Passed; semantic-only control returned no evidence |
| Database/dashboard and SQL/vector consistency | Passed |
| Release publish / EF snapshot consistency | Passed, no compiler warnings/errors reported |

Checks validate functionality and the specific cases exercised; they are not a clinical certification or comprehensive penetration test. Private raw measurements, resource samples and test fixtures remain in D:\LabMind\Logs. A sanitized measurement summary is included beside this report. Startup and persistent data were tested through service restarts; Windows itself was not rebooted.

## Delivery and references

Everything added for this project is under D:\LabMind. The live endpoint remains http://localhost:5103; administration is /admin.html. Credentials, tokens, SQL files, original/private documents, weights, caches and backups are excluded from Git. The final tracked-content credential scan is recorded at delivery; no credential-bearing configuration is committed.

Implementation references: [ASP.NET Core custom Identity stores](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/identity-custom-storage-providers?view=aspnetcore-8.0), [llama.cpp server API](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), [Qdrant hybrid concepts](https://qdrant.tech/documentation/search/hybrid-queries/). Chart.js 4.4.7 is vendored with its MIT license. Public source/model provenance and existing data-license notices remain in the repository.


Version 2.1 update: original-language-only response behavior and the raw-data administration panels described in this historical report have been superseded. See LANGUAGE-UI-REPORT.md for current language behavior, focused extraction, local translation, UI changes and new measured results. Earlier baseline measurements remain historical evidence.
