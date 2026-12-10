# LabMind 2.3 — general document-answer repair

10 December 2026. Built and deployed on the second PC only, D:\LabMind. Port remains http://localhost:5103. The application, SQL Server, worker and local model remain running.

## Root cause and changes

The uploaded handbook was correctly indexed, but two answer-selection paths were faulty: selected-file field questions accepted only narrow label-colon-value forms, and definition-style prompts often returned the page heading instead of the relevant source sentence.

The repair is general document logic, not a handbook FAQ. It contains no facility codes, device names, meeting values, service names or answer text from the user's file.

- Split extracted page text into real sentences while preserving wrapped paragraphs, times, identifiers and source pages.
- Normalize ordinary question filler and bilingual topic/field vocabulary; require subject evidence and the requested answer type.
- Rank the actual sentence matching the subject, department and predicate, rather than whichever page heading appears first. Shared page-based knowledge documents use the same sentence selector after their normal retrieval eligibility checks.
- Handle ordinary prose and existing structured fields. Explicitly absent facts produce an insufficient-evidence answer. Unsupported subject qualifiers cannot be satisfied by a coincidental word.
- Render bounded Arabic fields by copying values, names and identifiers directly from evidence; other passages use the unchanged local translator.
- Small private libraries (up to eight Ready files) can be searched through the same authorized source-sentence path even without selecting an individual file. Larger libraries retain scoped hybrid retrieval. Existing medical FAQ section/purpose logic remains in place.
- Preserve ownership, mode, category, deleted/active/Ready checks and server-built citations. Shared document retrieval thresholds are unchanged. No original uploads or knowledge records were deleted.

The existing extraction pipeline supports text-bearing PDF, DOCX, TXT, Markdown, HTML, CSV and XLSX. The repair operates on extracted text across these formats; it does not require re-uploading or re-indexing existing files.

## Actual validation

| Test | Result |
|---|---:|
| Original PDF + unseen randomized prose, EN/AR, missing facts and ownership | 57/57 |
| Different domain across TXT/MD/HTML/DOCX/XLSX/PDF | 18/18 |
| Existing bilingual field/ownership regressions | 40/40 |
| Different subjects in the same passage | 6/6 |
| Existing knowledge questions | 20/20 |
| Unrelated questions rejected | 10/10 |
| Real browser upload → indexing → selected-file answer | 7/7 |
| Broad 200-case regression screen | 160/200 |

The user's five reported questions initially produced either no answer or a page heading; all five now return the relevant source sentence. The unseen document uses newly generated identifiers, equipment names, counts and durations. A separate fictional museum guide tests a non-laboratory domain and six actual upload formats. Test fixtures are removed after testing; original files remain.

These are reproducible expected-fact/citation checks, not a guarantee that every possible question about every file is correct. The broad screen includes medical translation/purpose cases with remaining failures. Missing information, ambiguous wording, unsupported languages/phrasing, large document searches and complex tables can still require clarification. Scanned PDFs require readable text/OCR.

## Measured speed

For the five reported questions: mean 0.425s, median 0.294s, p95/maximum 1.071s. These are completed source-based responses, not a fake typing animation.

Existing knowledge benchmark (same 20 requests): mean 0.653s, median 0.368s, p95 2.099s, maximum 2.288s. Cold translations and system load may take longer. Upload extraction/indexing time is separate. Optional Qwen free-form generation remains slower; the original Qwen/E5/OPUS models are unchanged.

## Data and release

Active/Ready shared documents: 209; shared vectors: 2292; total vectors: 2297; pending indexing jobs: 0. No new external datasets, model downloads, paid APIs or runtime cloud inference were added.

[Machine-readable results](DOCUMENT-ANSWER-RESULTS.json) omit private original-source passages. Full raw local test evidence stays in D:\LabMind\Logs\document-fix, excluded from GitHub. Public tests contain only synthetic fixtures. Previous quality reports remain historical.

Refresh the browser with Ctrl+F5 and check the v2.3 footer. After a Windows restart, run D:\LabMind\start.bat.
