# LabMind AI

A local, document-grounded laboratory knowledge assistant for Windows. ASP.NET Core, SQL Server, multilingual embeddings, persistent Qdrant, and a Hugging Face language model run on the same computer. This is a genuine retrieval-and-generation application, not a predefined FAQ chatbot.

**Educational and technical use only. This application is not clinically validated and must not be used to diagnose, prescribe, or replace laboratory procedures or professional judgment.**

## Open the application

On the configured computer:

```powershell
cd D:\LabMind
.\start.bat
```

Open **http://localhost:5103** manually. The bootstrap administrator credentials are in `D:\LabMind\admin-access.txt`; keep that file private and change the password from the account menu. New accounts are created by an administrator. There is no public default password.

`stop.bat` stops verified LabMind tasks and processes only. It leaves SQL Server, Luma (5101), Folio (5102), and other applications running. `health-check.bat` reports service readiness. After Windows restarts, sign in to the configured Windows account and run `start.bat` again.

Automatic browser opening was excluded after automatic approval review rejected that launcher. Starting the services and opening the URL manually are separate steps.

## Architecture

```mermaid
flowchart LR
  UI[Browser on localhost:5103] --> API[ASP.NET Core 8 API]
  API --> SQL[(SQL Server: LabMindDB)]
  API --> Worker[Local Python worker :5113]
  Worker --> E5[Multilingual E5 INT8 embeddings]
  Worker --> Qdrant[(Persistent Qdrant local mode)]
  API --> Llama[llama.cpp :5114]
  Llama --> Qwen[Qwen3 1.7B Q4_K_M]
```

The API handles authentication, ownership, uploads, conversations, SQL records, and orchestration. A serialized Python worker performs extraction, token-aware chunking, embeddings, and Qdrant operations. Only authorized, ready SQL records can be used after vector retrieval; ownership is checked again before generation. The local LLM generates the answer from retrieved passages. Citation titles, URLs, pages, sections, and passages are built by the server from real records.

Code is organized into `Project/Controllers`, `Services`, `Repositories`, `Models`, `Migrations`, `wwwroot`, and `tests`. EF Core provides the unit of work and relational persistence.

## Configured hardware and models

The deployment computer has an Intel Core i5-3470 (4 cores, AVX), approximately 8GB RAM, and integrated Intel HD graphics. It has no NVIDIA/CUDA GPU. Shared graphics memory is not treated as dedicated usable CUDA VRAM.

- **Generation:** [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B), [bartowski Q4_K_M conversion](https://huggingface.co/bartowski/Qwen_Qwen3-1.7B-GGUF), 1,282,439,584 bytes, original Apache-2.0 license.
- **Embeddings:** [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small), [Xenova ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small), INT8 ONNX weights 118,308,185 bytes, original MIT license; 384 dimensions and a 512-token input limit.
- **Inference:** official llama.cpp Windows CPU build b12948, four generation threads at below-normal priority, one inference slot, 3,072-token context, CPU-only execution.
- **Embedding runtime:** ONNX Runtime CPU, two intra-op threads, batching of two passages.

The initial 0.6B model failed Arabic checks. The selected 1.7B model uses staged loading: embeddings and generation run in separate memory phases, and llama.cpp unloads the model on idle. Larger 4B/8B models were not downloaded. This choice limits reasoning, completeness, and Arabic fluency. See the actual evaluation report rather than assuming medical accuracy from model size or retrieval scores.

Model revisions, upstream weight hashes, and verified local hashes are recorded in `Project/model-provenance.json`. No model training, fine-tuning, paid API, OpenAI API, or external model inference is used.

## D-drive storage

Everything added for LabMind is rooted at `D:\LabMind`:

| Directory | Contents |
|---|---|
| Project | ASP.NET source, frontend, migrations, tests, documentation |
| Models | One GGUF LLM and one multilingual ONNX embedding model |
| Documents | Original acquired sources, provenance manifest, extracted chunks |
| Uploads | Files isolated under each user's numeric ID |
| VectorDatabase | Persistent Qdrant local-mode data |
| SQLData | LabMindDB MDF and LDF |
| Tools | Portable llama.cpp, EF tool, setup and management scripts |
| Python | Project-specific portable CPython and libraries |
| Cache | Hugging Face, pip, NuGet, Python bytecode, data-protection keys |
| Temp | Project process temporary files and private test state |
| Logs | Service logs and actual test results |
| Backups | Private SQL backups |

`environment.ps1` sets project-specific HF_HOME, HF_HUB_CACHE, PIP_CACHE_DIR, NUGET_PACKAGES, TEMP, TMP, PYTHONPYCACHEPREFIX, and DOTNET_CLI_HOME. No Docker Desktop or WSL was installed. Existing SQL Server, .NET, Git, and other working projects are reused. Portable Python 3.12 was added on D because it provides a stable binary runtime for these inference packages; the existing Python 3.14 installation was left unchanged.

Windows and existing software may still write their own metadata, logs, certificate-store records, or paging data to C. Free-space deltas on a running system do not prove which process caused them. LabMind's application assets, models, packages, documents, database files, and configured temporary paths are on D.

## Setup and reproducibility

Run `setup.bat` **as administrator** only when provisioning or restoring this deployment. Normal startup reuses the installed components and does not download them again.

Setup validates D-space and .NET, configures storage, creates only LabMindDB, installs portable dependencies, downloads models and frontend assets, builds the app, registers only LabMind tasks, and downloads the initial document batch. It never reinstalls SQL Server or Visual Studio.

The initial setup uses Windows integrated SQL authentication against `.\SQLEXPRESS2025`. The signed-in deployment account already has access. No SQL passwords are included in tracked files. Adjust only `private.settings.json` for a different authorized instance.

```powershell
# Additional corpus acquisition, with original license validation
D:\LabMind\Python\python.exe -X utf8 D:\LabMind\Tools\download-documents.py 230
D:\LabMind\Python\python.exe -X utf8 D:\LabMind\Tools\download-pmc.py

# Import acquired sources using an administrator login
.\import-documents.bat
```

Import can also be triggered in Administration. Repeated imports skip duplicate content hashes. Missing original files are reacquired by the download workflow rather than generating fake documents.

## SQL and vectors

`LabMindDB` is independent of existing databases. Its files are:

- `D:\LabMind\SQLData\LabMindDB.mdf`
- `D:\LabMind\SQLData\LabMindDB_log.ldf`

Tables cover Users, Roles, Documents, DocumentCategories, DocumentSources, DocumentChunks, IndexingJobs, ChatSessions, ChatMessages, MessageSources, UploadedFiles, UserFeedback, UnansweredQuestions, ApplicationSettings, and AuditLogs. EF migrations are committed. Database creation grants the existing SQL Server service account access only to the new database directory, not to other projects.

Qdrant runs in its officially documented **persistent local mode**, embedded in the Python worker, with a cosine collection named `labmind` and 384-dimensional vectors. This avoids Docker/WSL overhead on the older Windows system. Operations are serialized through one worker. It is suitable for this small local corpus; it is not a clustered production Qdrant server.

Vector payloads contain document ID, owner ID, knowledge-base flag, category ID, and text. All three knowledge modes apply filters during vector retrieval and SQL validation. The collection is never searched without the active user's source restrictions.

## Documents and ingestion

Supported upload formats: PDF with a text layer, DOCX, TXT, Markdown, HTML, CSV, and XLSX. Limits: 30MB per file, up to ten files in a request, 60MB total multipart request. Office archives are checked for file-type signatures and expanded-size limits.

The pipeline validates and hashes the file, extracts text and available page/section information, removes HTML scripts/navigation, retains table rows where supported, generates chunks and embeddings, persists vectors, and marks the document ready only after successful indexing. Jobs survive restarts, failed documents show errors, and uploads/re-indexing can be retried. Private uploads receive priority over bulk knowledge-base jobs.

Chunks use approximately **400 E5 wordpiece tokens with an 80-token overlap**. The requested larger 500–800-token chunks would exceed this embedding model's 512-token limit after prefixes and metadata. PDF layout extraction and simple Office/HTML tables are supported, but complex table structure, merged cells, and scanned PDFs are not guaranteed. OCR is not installed; scanned PDFs without text are rejected clearly.

Document deletion immediately excludes SQL records from retrieval and removes associated vectors. Re-indexing rebuilds stable document-chunk vector IDs. Original documents and extracted text stay on D. The corpus contains actual source text, not synthetic FAQ seed questions.

## Knowledge modes and conversations

1. **Laboratory knowledge base:** the administrator's prepared, source-attributed references.
2. **My uploaded documents:** only the signed-in user's uploads; these may concern any subject.
3. **All knowledge sources:** prepared references plus that user's uploads.

Users can select categories and individual documents. They can create, rename, revisit, and delete conversations, ask follow-up questions, and switch topics. Context is limited to relevant previous questions in the same knowledge scope. User conversations and upload previews are access-controlled.

The UI supports English, Arabic, mixed terminology, automatic message direction, dark/light themes, responsive layouts, Markdown, tables, code, copying, feedback, document status, source expansion, and model health. JavaScript/CSS libraries are vendored locally; the interface does not depend on a CDN at runtime.

Answers are displayed after generation and citation validation. Token-by-token answer streaming is not implemented. Cancellation aborts the pending generation request.

## Retrieval and grounding

Questions are embedded with the E5 `query:` prefix; document passages use `passage:`. Dense cosine retrieval is combined with lexical overlap inside the authorized candidate set. Top-K and minimum similarity can be configured in Administration within bounded ranges.

The LLM receives actual retrieved text and returns structured JSON with its answer and selected evidence number. The API rejects invalid source numbers, empty answers, unsupported numeric tokens, and certain diagnostic/prescribing phrasing. It builds citations using only authorized document records. It does not display invented model quotations, titles, URLs, or page numbers.

A retrieval score is **not** an accuracy percentage. A valid citation proves that the cited record exists and was retrieved; it does not automatically prove every generated claim is entailed. The small model can still omit information, confuse related concepts, or add unsupported statements. Read the passages and seek professional verification.

When evidence is missing, the assistant returns an explicit insufficient-evidence response. Manufacturer instructions and study findings must retain their context. Reference ranges are method-, population-, equipment-, and laboratory-dependent.

## Sources and redistribution

See `Project/knowledge-sources.json`, `Project/DATA-LICENSE.md`, and the final implementation report for actual acquired/imported/rejected counts.

The source collection includes MedlinePlus medical-test text, HL7 FHIR R5, CMS CLIA educational materials, FDA laboratory guidance, and selected licensed PubMed Central research. Source organizations, URLs, licenses, retrieval dates, and available publication/version metadata are retained.

MedlinePlus medical-test information is government-produced public-domain text; its separately copyrighted encyclopedia/drug material is excluded. FHIR R5 is CC0. Government source text does not imply that third-party images are reusable. PMC article-specific terms vary and are checked individually.

The current WHO biosafety PDF was imported after following its current official link. Refused or obsolete WHO/CDC/OSHA/NIST URLs are separately recorded as rejected. Restricted ASTM standards and manufacturer manuals without verified reuse permission are not redistributed. Missing manufacturer-specific evidence must produce a fallback, not invented equipment configuration instructions.

Downloaded originals, uploaded documents, vectors, SQL files, chat history, credentials, caches, and logs are excluded from Git. No medical document is published merely because it is publicly reachable. This repository distributes acquisition scripts and source metadata, not the entire document archive.

## Administration and API

The dashboard provides document/page/chunk/vector counts, categories, indexing jobs and failures, uploads, conversations, unanswered questions, feedback, average measured response time, model/service information, disk/RAM information, and user access management. GPU metrics are explicitly unavailable on this CPU deployment.

Authentication uses a private cookie, password hashes, role checks, login lockouts, same-site cookies, same-origin checks, and a required mutation header. Data-protection keys and private settings are restricted to the local deployment account, administrators, and SYSTEM.

Main API routes:

| Method | Route | Purpose |
|---|---|---|
| POST | /api/auth/login | Sign in |
| GET | /api/auth/me | Current user |
| POST | /api/auth/password | Change own password |
| GET | /api/health | Service readiness |
| GET/POST | /api/sessions, /api/chat | Conversation list and grounded generation |
| GET/PATCH/DELETE | /api/sessions/{id} | History, rename, delete |
| GET | /api/documents, /api/categories | Authorized document library |
| POST | /api/documents/upload | Multipart upload |
| GET | /api/documents/{id}/content | Authorized extracted preview |
| POST | /api/documents/{id}/reindex | Re-index an authorized document |
| DELETE | /api/documents/{id} | Delete an owned/admin-managed document |
| POST | /api/documents/import | Administrator manifest import |
| POST | /api/feedback | Feedback on an owned conversation message |
| GET | /api/admin/metrics, /api/admin/review | Administrator operations and review |
| GET/POST/PATCH | /api/admin/users | User management |
| GET/PUT | /api/admin/settings | Bounded retrieval settings |

Mutation requests require `X-LabMind: 1`. The worker on 5113 and inference server on 5114 bind to loopback and require private keys. Those keys must never be sent to the browser. Authentication is intended for this local deployment; internet exposure requires a separate deployment/security review.

## Evaluation and backup

Independent evaluation questions are in `Project/tests/evaluation-questions.json`. They are never imported into the knowledge base. Tests exercise actual retrieval and local inference, Arabic/English support, context, source modes, uploads, deletion, isolation, and citations. Actual raw results and measured timing are retained privately in Logs; a sanitized report is prepared for the repository.

See `Project/IMPLEMENTATION-REPORT.md` for measured outcomes and remaining limitations. Automated source-title matching is a retrieval diagnostic, not clinical answer accuracy. Any manual correctness/faithfulness review is identified separately.

A copy-only SQL backup can be created with `Tools/backup.ps1`; it uses CHECKSUM and RESTORE VERIFYONLY. For a full consistent offline snapshot, stop LabMind and back up Documents, Uploads, VectorDatabase, SQLData or the SQL backup, private configuration, and encryption keys. These contain private data and must never be committed.

## Interface

![Knowledge assistant](Project/docs/screenshots/welcome.png)

![Document library](Project/docs/screenshots/library.png)

![Administration](Project/docs/screenshots/admin.png)

![Mobile layout](Project/docs/screenshots/mobile.png)

## GitHub

The source repository is prepared locally. **Do not push until the owner supplies the LabMind repository URL.** Existing Luma/Folio repositories are unrelated publication targets and are not used for LabMind.
