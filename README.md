# LabMind AI

## Current release — v3.1, 10 December 2026

Running on the second computer in D:\LabMind at http://localhost:5103. Use Ctrl+F5; footer v3.1.

Reviewed knowledge completeness improved from **61/100 to 95/100** in the development/regression set. Four cases remain partial and one Arabic comparison has no accepted translation. **24/24** answerable file questions, **111/111** laboratory arithmetic/parser/ownership checks and **6/6** actual private report workflows passed. These are specific tests, not clinical validation or a universal accuracy guarantee.

The local model organizes approved evidence through a compact constrained decision; the server renders source clauses and citations. It does not freely invent medical prose. Mean measured knowledge-answer time was **3.94s**, file answers **1.99s**, and laboratory overviews **3.77s**. Cold translation can exceed ten seconds.

All 209 original shared documents remain Ready. One public-domain MedlinePlus nutrition summary was added: **210 shared documents** now. Original source files, models and ports remain.

Read [the comprehensive report](COMPREHENSIVE-REPORT.md), [actual results](COMPREHENSIVE-RESULTS.json), and [case index](COMPREHENSIVE-CASES.md). Initial novel-question failures are reported separately from post-fix retests. Historical reports below describe earlier versions.


## Historical release — v3.0, 10 December 2026

Runs on the second computer in D:\LabMind at http://localhost:5103. Use Ctrl+F5; footer v3.0.

Default answers now use the local model to organize complete approved evidence clauses in Arabic or English, with source citations and strict validation. This constrained generation cannot add new clinical claims. A new laboratory-results view accepts reviewed private reports or manual rows, displays checked low/high/reference comparisons immediately, and adds a model-organized overview with source-linked educational notes.

Measured warm chat probes: **1.83–6.76s** (9/9 targeted fact/source checks). Synthetic lab overview: **6.28s Arabic, 7.07s English**; checked tables appeared before inference. **96/96** lab checks and **18/18** laboratory browser checks passed. Ten seconds is a target, not a guarantee under cold start or load. These are specific test results, not clinical validation or broad medical accuracy.

See [the current release report](MODEL-LAB-RELEASE.md) and [actual results](MODEL-LAB-RESULTS.json) for scope, sources, privacy, measurements and remaining limits. The previous reports below describe historical releases.


## General document-answer repair — v2.3, 10 December 2026

Repaired prose sentence selection for uploaded files and shared page documents, preserving source citations and the existing local models. The five reported PDF questions now select the actual facts instead of headings or empty field matches. This is general source extraction; no handbook answers were hardcoded.

Original/unseen prose checks: **57/57**; another domain across six formats: **18/18**; existing bilingual file checks: **40/40**. Reported-question mean: **0.42s**. These tests do not guarantee universal correctness.

See [the current document repair report](DOCUMENT-ANSWER-REPORT.md) and [actual results](DOCUMENT-ANSWER-RESULTS.json). Running on the second PC in D:\LabMind at http://localhost:5103. Use Ctrl+F5; footer v2.3.

## Answer quality update — v2.2, 7 December 2026

Implemented on the second PC in D:\LabMind. Open **http://localhost:5103** and use Ctrl+F5. Original models, ports, UI and database knowledge remain.

Source-purpose selection, Arabic topic normalization, terminology, conversation context and uploaded-file scope were improved. Uploading selects new files and waits for real indexing. Random private-file/ownership checks: **40/40**.

Same 20 source requests: mean **0.31s** (previous 1.13s), p95 1.11s, maximum 1.57s. Optional generation remains slower.

Agent source review: **73/80** across 80 development/regression questions; main automated screen **160/200**. These are not clinical validation or an independent accuracy guarantee; minor grammar/transliteration differences were not counted as factual errors. See [the current report](ANSWER-QUALITY-REPORT.md) and [actual answers/verdicts](ANSWER-QUALITY-RESULTS.json). Historical results below describe the previous release.

## Historical QA audit — 7 December 2026

**Broad bilingual medical release acceptance did not pass.** This running academic demo must not be described as clinically validated or 95% accurate.

See [QA-Report.md](QA-Report.md), [actual cases](QA-Cases.md), and [machine-readable results](QA-Results.json). The audit executed 280 primary case definitions plus functional/security/UI regressions. The main automated screen improved from 98/200 to 145/200, but the final strict source-based review found only 8/20 fully correct answers (6/10 English, 2/10 Arabic). Automated pattern/source presence is not factual accuracy. Rare medical terminology, Arabic relationships and wrong-purpose excerpts remain limitations.

The final 20 source latency probes averaged 1.13 seconds (median 0.60, p95 3.04, maximum 3.96); this sample includes first translations and repeat requests and is not a universal guarantee. Four generated-mode probes averaged 21.69 seconds, with mean real first-token time 12.81 seconds. The original local models were retained. Source mode is the practical default; free-form generation remains slower and requires source verification.

Current interface checks passed 24/24, including laptop/mobile sidebar visibility, conversation search, inline Remember me, sign-in actions, copy-handler content, real regeneration, sanitization and Arabic RTL. Existing administration checks passed 18/18. All original 209 active KB documents remain Ready, with 2,292 shared vectors and 2,294 total vectors including the two existing private uploads.

Run start.bat on the second computer and open http://localhost:5103. Use Ctrl+F5 after this update. Reproducible scripts and the exact evaluation methodology are linked in the report. Older performance/language reports below describe earlier, narrower checks and do not supersede the final QA findings.


Local laboratory document retrieval with **concise source-based answers in the question language** and optional **streamed local-model drafts**. The existing ASP.NET Core application, SQL Server database, documents, conversations and models are retained.

Educational and technical use only. Retrieved text, model output and source citations are not independent clinical validation.

## Start on the configured computer

```powershell
cd D:\LabMind
.\start.bat
```

After the services finish warming up, open **http://localhost:5103** manually. Initial administrator credentials remain in the private `D:\LabMind\admin-access.txt` file. There is no public default password. Users can register; registration always assigns the **User** role.

Administration: **http://localhost:5103/admin.html**. After restarting Windows, sign in to the configured Windows account and run `start.bat` again. SQL records, uploaded files and vectors persist on D.

`stop.bat` stops verified LabMind processes only. It does not stop SQL Server or modify Luma/Folio. `health-check.bat` checks the local services. Normal startup does not download dependencies again.

## Answer styles and measured speed

- **Source answer · your language** is the default. It selects concise, relevant evidence and returns Arabic for Arabic questions and English for English questions, unless a language is selected explicitly. Structured measurement lists are localized from retrieved fields; other cross-language excerpts use local OPUS-MT translation. Original passages remain unchanged in the source cards, with server-built citations. Machine-translated text is labeled.
- **Generated draft · slower** uses the unchanged local Qwen model. Actual SSE tokens are relayed while the model generates them. The UI labels live text as a draft, then replaces it after citation/numeric/safety checks. Stop cancels inference and discards the unverified draft.
- Searching, context preparation, generation and validation status events reflect actual work. Completed answers are never animated to imitate generation.

On the configured i5-3470 / 8GB CPU-only computer, a 13-case language/quality run completed in approximately **0.05–4.91 seconds after warm-up**. Earlier uncached translation trials sometimes exceeded five seconds, including a six-second platelet answer. Translation cache misses and system load can increase latency. This is retrieval plus local translation, **not a five-second Qwen generation claim**. The earlier short generated-file benchmark took **12.98 seconds**, with an internal first token at **8.71 seconds**. Longer generated answers can take considerably longer.

See [the current language and interface report](Project/LANGUAGE-UI-REPORT.md) and [the earlier performance and implementation report](Project/PERFORMANCE-UPGRADE-REPORT.md) for baseline comparisons, timing stages, test definitions, hardware pressure and remaining limitations.

## Architecture

```mermaid
flowchart LR
 UI[Browser :5103] --> API[ASP.NET Core 8]
 API --> SQL[(LabMindDB)]
 API --> Worker[Python worker :5113]
 Worker --> BM25[Scoped BM25 index]
 Worker --> E5[Multilingual E5 INT8]
 E5 --> Qdrant[(Persistent Qdrant local mode)]
 API --> Extract[Original source answer]
 API --> Llama[llama.cpp :5114]
 Llama --> Qwen[Qwen3 1.7B Q4_K_M]
```

The API validates users, sessions, ownership, knowledge mode and document state. For cross-language source answers, a local ONNX Marian translator operates only on the authorized excerpt; its persistent translation cache is user/document/content/model-version scoped. It passes only authorized active/Ready document IDs to retrieval, then rechecks the returned evidence against SQL. The Python worker handles extraction, ingestion embeddings, BM25 and Qdrant. Documents are embedded during ingestion/reindexing, never again for each question.

The optional local generator receives bounded evidence and a small amount of relevant conversation context. Source titles, URLs, pages, sections and text always come from authorized SQL records.

### Models and runtime

- Generation: [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B), [Q4_K_M conversion](https://huggingface.co/bartowski/Qwen_Qwen3-1.7B-GGUF), 1,282,439,584 bytes; original Apache-2.0.
- Embeddings: [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small), [Xenova ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small), 118,308,185-byte INT8 model; original MIT; 384 dimensions.
- llama.cpp b12948: CPU, four threads, one generation slot, 3,072-token context, batch 256 / microbatch 128, resident model and prompt-prefix caching.
- ONNX Runtime CPU: resident tokenizer/session, two intra-op threads. Startup warms the embedding and local translation models.
- Source translation: Helsinki-NLP OPUS-MT en→ar and ar→en, Xenova quantized ONNX conversions, Apache-2.0 original models. See [translation provenance](Project/translation-provenance.json). Medical terms are protected by a bilingual glossary; numbers, negation and supported unit representations are checked. Unsupported/unsafe translations produce a clarification with access to the original source.
- Keep `LowMemoryMode=false` with this resident startup configuration.

No model replacement, training, paid API or cloud AI inference was introduced. See [model provenance](Project/model-provenance.json). The legacy i5 and limited free RAM still constrain generation; unavailable GPU/VRAM measurements are not invented.

## Hybrid retrieval

Default ranking:

```text
score = 0.50 × normalized BM25 + 0.50 × normalized semantic
normalized BM25 = scoped BM25 / highest candidate BM25
normalized semantic = clamp((E5 cosine - 0.50) / 0.50, 0, 1)
```

Both methods operate on the same authorized document IDs. Their candidate union is deduplicated by vector ID and retains one-method matches. Raw BM25 and cosine values are never added directly. Keyword-only and semantic-only modes are available.

Arabic normalization folds diacritics and alef variants. Curated bilingual medical aliases and exact equipment identifiers expand queries; these are terminology labels, **not stored FAQ answers**. Explicit topic guards reject passages missing the requested recognized concepts. Purpose selection favors relevant definition/function/preparation/result sections after fusion; it does not change the displayed fusion formula.

The normal semantic threshold remains 0.77. Hybrid mode also accepts strong lexical evidence when normalized BM25 is at least 0.90 and every recognized concept/identifier occurs in the authorized passage. A separate test verifies this lexical-only path without lowering the semantic threshold.

The administration interface uses labeled forms, permission cards, readable monitoring cards and retrieval tables; raw JSON is not presented as the normal UI. Navigation cancels stale fetches and isolates each page container.

Query embedding caches are bounded and keyed by user. Private corpus caches include user, authorized IDs and vector revision. A shared corpus cache is used only for explicitly shared-KB requests whose IDs were authorized and filtered by SQL; no private text enters that cache. Document mutations invalidate corpus caches; authorization is reapplied on every request. Rankings/settings are recomputed, and no final answers or private conversations are cached across users.

Terminology reference resources: [NLM MeSH](https://www.nlm.nih.gov/mesh/meshhome.html), [MedlinePlus Arabic resources](https://medlineplus.gov/languages/arabic.html). No third-party translated leaflet or new MeSH dataset was copied in this upgrade.

## Identity, permissions and recovery

ASP.NET Core Identity `UserManager`, password policies and data-protected reset tokens use a custom store over the existing Users table. Existing compatible PBKDF2 hashes, IDs and roles are preserved.

- Sign in/up/out, Remember Me, profile editing and password changes.
- Expiring cookie sessions, security stamps, individual/all-session revocation and last-login tracking.
- Login throttling and temporary account lockout after five failed attempts.
- Administrator account creation, profile/access/role editing and suspension.
- Transactional protection for the last active administrator.
- Permission changes invalidate existing sessions.
- Offline recovery: an administrator issues a private, single-use reset link that expires after 30 minutes. No SMTP server or email verification service is configured; the application does not claim to send recovery emails.

Regular users can access their own conversations and uploads plus active shared knowledge. Backend authorization applies independently of frontend visibility. Administrative analytics/debugging exclude private document passages and conversation/question text by default.

HTTP-only SameSite cookies, custom-header/origin CSRF checks, EF parameterization, HTML sanitization, CSP, upload validation, private service keys and bounded chat concurrency remain enabled. Deployment is bound to localhost; expose it elsewhere only with an appropriate separate hosting/security configuration.

## Administration

The separate responsive light/dark administration layout includes:

Overview; Users; Roles and Permissions; Knowledge Base; Document Management; Indexing Jobs; Usage Analytics; User Feedback; Unanswered Questions; RAG Settings; Retrieval Testing; System Monitoring; Audit Logs.

User management supports search/filter/sort/pagination, edits, suspension, reset links and session revocation. Shared document management supports metadata, activation/deactivation, deletion, reindexing and retrying failed documents. Vector counts are read from Qdrant. Deactivation removes vectors; reactivation queues indexing.

Charts use actual SQL records and UTC date filters. Definitions are returned by the analytics API. Existing registration dates that were not recorded remain unknown. Historical failures include attempts later retried/deleted. Source and generated response averages are displayed separately. Answered/unanswered charts are request outcomes, not measured medical accuracy.

Monitoring reports model/service health, CPU/RAM/storage, vectors, jobs and actual request/inference timings. Unsupported GPU/VRAM values are unavailable. There is no expensive continuous inference monitor.

RAG settings are SQL-backed and validated: answer style, search mode, equal/default weights, candidates, TopK, relevance thresholds, context/output limits, history, timeout, temperature, caching and streaming. Weights must sum to one. Model tokenization enforces generated-context limits.

## Documents, data and storage

The existing shared corpus contains **209 active knowledge documents**. Existing private uploads and database history are preserved. See [source metadata](Project/knowledge-sources.json), [data licenses](Project/DATA-LICENSE.md) and the historical implementation report for acquisition details.

Supported uploads: searchable PDF, DOCX, XLSX, TXT, Markdown, HTML and CSV. Limits: 30MB/file, ten files/batch, 60MB/request. Scanned PDFs need a text layer; OCR is not included. Complex/rotated tables and some PDF layouts can extract imperfectly.

All project additions are under `D:\LabMind`:

| Path | Contents |
|---|---|
| Project | Source, frontend, migrations, tests, reports |
| Models | GGUF and ONNX weights |
| Documents / Uploads | Acquired originals, extracted text, private uploads |
| VectorDatabase | Persistent Qdrant data |
| SQLData | LabMindDB MDF/LDF |
| Tools / Python | Portable runtimes and management scripts |
| Cache / Temp / Logs | Dependency/model caches, temporary files, diagnostics |
| Backups | Private pre-upgrade SQL/application backups |
| Builds | Ignored deployment staging |

`environment.ps1` directs project caches, NuGet/pip/Hugging Face paths, Python bytecode, temporary files and .NET CLI state to D. Existing Windows/software may still write their own OS metadata or paging data to C. No large C-drive component was installed for this upgrade.

SQL changes reuse LabMindDB and existing entities, add UserSessions/RequestMetrics and necessary fields/indexes, and preserve existing records. The pre-upgrade backup passed checksum verification. No unrelated database was changed.

## Setup, build and tests

On an already provisioned deployment, use `start.bat`. For provisioning, run `setup.bat` as administrator after reviewing local prerequisites and source-license conditions. Normal startup reuses the installed components. Private settings and keys are generated locally and never committed.

```powershell
. D:\LabMind\environment.ps1
Set-Location D:\LabMind\Project
dotnet restore --locked-mode
dotnet build -c Release --no-restore
```

Deployment should stop only verified LabMind processes before replacing runtime files, then restart the services with `start.bat`.

Independent test scripts are in `Project/tests`. Run `upgrade-integration.py` first to generate private synthetic fixture state; then the source, hybrid, lifecycle, final-delivery and streaming/cancellation checks. They create QA users/documents and should be run on a backed-up development deployment. Test result files and fixture credentials stay under ignored Logs; public reports contain aggregate results.

Screenshots: [chat](Project/docs/upgrade-screenshots/chat.png), [administration](Project/docs/upgrade-screenshots/overview.png).

## Limits

Free-form generated Arabic and factual synthesis remain unreliable on the small Qwen model. The source default now localizes focused evidence instead of returning an English paragraph for an Arabic question. Local machine translation can still have stylistic or semantic limitations; original source passages remain available for review. Retrieval can miss relevant passages, and source content itself may be incomplete, historical or inappropriate for a particular situation. Original-source fidelity does not prove clinical correctness.

The five-second source-answer target assumes warmed services. A measured service restart/warm-up took about 40 seconds with a warm OS file cache; physical power-on time was not measured. Generation time depends on prompt length, memory pressure and other applications.

GitHub contains code, source metadata, licensed frontend assets and reports. Database files, original documents, private uploads, model weights, tokens, passwords, caches and backups remain excluded.

Historical English-only replies are preserved as existing conversation records. Start a new conversation and refresh the browser with Ctrl+F5 to use the current interface and response behavior.
