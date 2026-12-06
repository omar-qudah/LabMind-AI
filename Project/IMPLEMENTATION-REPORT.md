# LabMind AI deployment report — 2026-12-03

Project is installed and running on the second computer, under D:\LabMind. No project source, models, documents, or database files were created on the first computer.

## Delivered state
- URL: http://localhost:5103
- Startup: D:\LabMind\start.bat
- Manual browser shortcut: D:\LabMind\OPEN-LabMind.url
- Administrator: admin; initial private password is in D:\LabMind\admin-access.txt.
- SQL Server: .\SQLEXPRESS2025; independent LabMindDB.
- MDF/LDF: D:\LabMind\SQLData\LabMindDB.mdf and LabMindDB_log.ldf.
- Vector storage: D:\LabMind\VectorDatabase; Qdrant persistent local mode, 384 dimensions.
- All three local service checks returned ready: SQL, embeddings, local inference.
- Final release build succeeded with zero errors and zero warnings.

## Hardware and selected models
Intel i5-3470, 4 physical cores, approximately 8GB RAM, Windows 10 Pro 1809. Integrated Intel HD graphics; no NVIDIA CUDA GPU or usable dedicated CUDA VRAM.

Selected generation model: Qwen3-1.7B Q4_K_M, 1,282,439,584 bytes, Apache-2.0 origin. See model-provenance.json for pinned revision and verified upstream SHA256. Initial 0.6B and a 1.5B candidate were examined after observed Arabic and grounding failures; they are not active.

Embedding model: multilingual-e5-small ONNX INT8, 118,308,185 bytes, MIT origin, 384 dimensions. llama.cpp b12948 runs locally on CPU with 3,072 context tokens. Four inference threads run below normal process priority. Embedding and generation stages are serialized; embeddings unload after requests and the LLM sleeps on idle, releasing model/cache memory. Approximately 2.6GB available RAM was observed at idle after this change. This is an observed snapshot, not a guarantee or full-run peak measurement.

## Actual source acquisition and SQL/vector state
- Successfully downloaded source documents: 254.
- Downloaded but excluded as primarily non-laboratory imaging, examination or behavioral screening: 44.
- Rejected acquisition URLs: 11; original rejection reasons retained.
- Active prepared knowledge-base documents: 209.
- Ready prepared documents: 209.
- Currently failed prepared documents: 0.
- PDF pages recorded: 249.
- Active SQL chunks: 2294; actual persistent vectors: 2294.
- Duplicate content is skipped by SHA256. SQL/history records include historical failures, soft deletions and synthetic test fixtures; these are not counted as active prepared documents.

Sources include MedlinePlus public-domain medical-test information, HL7 FHIR R5 CC0, CMS/CDC CLIA educational materials, FDA laboratory guidance, three article-specific licensed PMC papers, WHO biosafety fourth edition under CC BY-NC-SA 3.0 IGO, HAPI HL7 v2 project documentation, and BSD-licensed python-astm authored implementation documentation. The latter is historical implementation documentation, not a normative ASTM standard or manufacturer manual.

knowledge-sources.json contains source titles, URLs, license information, acquired hashes, eligibility and rejection records. Original source files and complete private acquisition logs are on D and excluded from Git. The old WHO link returned HTML; the current official publisher link yielded the verified 124-page PDF. The retired PMC OA API was replaced with the supported NCBI BioC interface.

## Features
Real multilingual embeddings and local LLM generation; category/document/source-mode retrieval filters; SQL ownership validation; prepared knowledge, private uploads, and combined modes; private conversation history; context-aware follow-ups; upload validation, extraction and persistent indexing; re-indexing/deletion; source passages/pages/sections; feedback; roles and user management; administration metrics and retrieval settings; light/dark and responsive Arabic/English chat.

PDF text, DOCX, XLSX, CSV, HTML, Markdown and TXT ingestion were exercised with synthetic fixtures. No patient records were used.

## Actual testing — no inferred accuracy
- Initial 0.6B baseline: 100 questions completed. This revealed factual Arabic failures, incorrect source selection and some out-of-domain answers. It was rejected for deployment. Raw baseline results remain in Logs/baseline-0.6B-evaluation-results.json.
- Integration checks: 27/27 passed, including source modes, user isolation, private previews, conversation controls, re-indexing, deletion and worker authentication.
- Format checks: 12/12 passed, including PDF page tracking, HTML script removal, all supported file formats and English retrieval from a genuinely new Arabic upload.
- UI checks: desktop/mobile authentication and local assets loaded, no observed JavaScript exceptions or horizontal overflow in the checked viewports.
- Initial independent retrieval diagnostic: 90 questions, 84 with an expected source-title label. Candidate retrieval found an expected-title source in the first 12 hits for 80/84 (95.24%). This is a title-label retrieval diagnostic, not medical answer accuracy; six questions lacked such a title label.
- Selected 1.7B model: eight targeted requests completed: five generated answers and three safe fallbacks/policy refusals. They were manually inspected; some responses were incomplete or imperfectly supported. This is not an 80% accuracy measurement.
- The owner explicitly requested stopping the extended evaluation to meet a submission deadline. A full 100-question evaluation of the final 1.7B release was therefore not completed. No estimated 80%, 90% or clinically validated accuracy is claimed.
- Observed selected-model targeted response times were approximately 3–71 seconds, including fast refusals. Some substantive answers took 37–62 seconds on this computer. Do not expect cloud-model speed.

## Issues addressed
Fixed JSON transfer framing between API and worker, native PowerShell stderr handling, orphan-process file locks during rebuild, source-mode/ownership isolation, unsupported entity/protected-data handling, numeric notation differences between English/Arabic, citation metadata construction, and inappropriate result-section ranking for general function/definition questions. The final ranker uses semantic similarity, lexical overlap and generic question-purpose/section matching; evaluation answers were not inserted into the knowledge base.

## Remaining limitations
The small local model can still omit information, mistranslate terminology or add unsupported claims. A real retrieved citation does not prove every generated claim. Review source passages. This application is educational and is not clinically validated; do not use it for diagnosis, treatment, universal reference intervals or unverified instrument configuration.

Complex PDF tables, rotated text and merged structures may extract incompletely. Scanned PDFs require a text layer; OCR is not installed. Responses are returned after validation rather than token-streamed. Source coverage is strongest in general laboratory tests; restricted manufacturer manuals and paid ASTM standards are not bundled. Numeric validation is token-level, not clinical unit/range validation.

Windows itself was not rebooted during development. Storage is persistent, SQL service configuration is reused, and start.bat orchestrates the local services. The first two chatbot applications and their ports were left unchanged. Windows may write its own small task/certificate metadata or paging data to C; all new large application components and configured data/cache/temp paths are on D.

## Publication and access
No GitHub push is authorized until the owner supplies a LabMind repository URL. Models, originals, uploads, SQL files, vectors, private settings, keys, histories and logs are excluded from publication. Initial administrator credentials are generated randomly, never hardcoded.

Automatic approval review rejected the browser-opening launcher with “blocked by policy.” The services run normally; open the local URL or OPEN-LabMind.url manually.


Final live Arabic check: HTTP services 5101, 5102 and 5103 returned 200. The final red-blood-cell response correctly mentioned oxygen transport but incorrectly claimed oxygen production. This is a factual generation failure. No 80% accuracy claim is supported; source citations do not guarantee factual correctness. Final request took about 125 seconds. The application remains running at the owner's request to stop extended work for submission.


December 6, 2026: this historical report is superseded for current runtime/authentication/performance behavior by PERFORMANCE-UPGRADE-REPORT.md. The earlier generation failures remain historical evidence, not current accuracy claims.
