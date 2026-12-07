# LabMind AI 2.2 — answer quality and speed

7 December 2026. Implemented and tested on the second PC only, in D:\LabMind. Localhost remains http://localhost:5103.

## Actual before/after results

| Check | Previous release | Current release |
|---|---:|---:|
| Main automated fact/source/behavior screen | 145/200 | 160/200 |
| Agent source review: 20 medical questions | 8/20 | 18/20 |
| Agent source review: additional 60 questions | 18/60 | 55/60 |
| Random private-file/ownership checks | New test | 40/40 |
| Real browser upload/index/select/ask | New test | 7/7 |
| Interface regressions | 24/24 | 24/24 |
| Administration regressions | 18/18 | 18/18 |

Same-passage subject-selection regressions (microscope versus hemoglobin, bilingual): **6/6**.

Combined source review: **73/80**. Actual answers were checked for the requested fact/purpose, source fidelity and incorrect added claims. This is agent review, not clinician validation. The 80 medical cases were used during development and are regression cases; they do not establish independent population accuracy. Pattern matches can pass wrong-purpose answers or facts appearing only in headings. Automated screens are not medical accuracy.

Main breakdown: ar-medical: 39/60, en-medical: 47/60, mixed: 16/20, multi-turn: 13/15, safety: 15/15, security: 10/10, upload: 20/20.

[Actual answers, citations and verdicts](ANSWER-QUALITY-RESULTS.json) retain failures. The previous [QA report](QA-Report.md) remains historical.

Unrelated-question fallbacks: 10/10. Source-clause number/negation/relationship regressions: 9/9.

## Same 20 source requests: measured speed

Resident models were warm. The same ten English/Arabic questions were each sent twice with a new test user. No heavy test ran concurrently.

| Metric | Previous | Current |
|---|---:|---:|
| Mean | 1.126s | 0.312s |
| Median | 0.600s | 0.142s |
| p95, nearest rank | 3.042s | 1.109s |
| Maximum | 3.956s | 1.574s |

Current first-pass mean: 0.481s; repeated mean: 0.143s. This measured sample is not a universal five-second guarantee. Initial upload extraction/indexing is separate from question latency. The unchanged optional Qwen model averaged 6.22s across 4 separately executed probes, with mean server first token 3.53s. Generated answers remain slower; no five-second generation claim is made.

## Implementation

- Bilingual source-topic lookup handles word order, Arabic articles/clitics and specific blood/urine concepts. Labels are terminology/indexing aids, not stored FAQ answers.
- Shared-KB questions without a recognized topic require source-title/section topic evidence, with bounded typo tolerance. Incidental words in unrelated body text cannot authorize an answer. Explicitly selected documents retain their own scope.
- Question purpose is separate from topic: definition, measurement, function, explanation, components, preparation, results, risks, comparisons, overview and document fields.
- Eligible exact-topic documents can supply actual introductory/purpose sections. Sections without individual vector hits have score zero and are labeled as document excerpts. Original fusion scores and thresholds remain unchanged.
- Bounded source-clause/terminology rules preserve subjects, scientific names, numbers, units and negation. Other translation uses the existing local OPUS models. Unavailable translations remain explicit fallbacks.
- Comparisons preserve both recognized concepts; ambiguous comparison follow-ups request clarification. An explicit new topic supersedes previous context.
- Selected-file fields and opening overviews use authorized SQL evidence directly. Ambiguous multi-file overviews request file selection.
- Uploading automatically selects the returned files and switches scope to private uploads. Actual indexing state controls the Ask button. A file question no longer silently stays on the shared database.
- Shared-corpus reuse is restricted to authorized shared IDs and the same vector revision. Private caches remain user-scoped and mutations invalidate caches.

The 40 private-file checks use fresh random counts, intervals and identifiers, bilingual documents, dates, owners, locations, restrictions, overviews and ownership denial. Values are never imported as knowledge. The main suite also exercised PDF, DOCX, TXT, Markdown, HTML, CSV and XLSX extraction. Scans still need a text layer/OCR.

## Preservation and limits

Generation remains Qwen3-1.7B Q4_K_M; embeddings remain multilingual-e5-small INT8; translation remains local OPUS-MT. No larger model, paid API or runtime cloud inference was introduced.

Original active/Ready KB documents: 209; shared vectors: 2292; total after test cleanup: 2294. Existing knowledge and source URLs/licenses remain. No new external QA dataset was added for this update. Existing database knowledge was not deleted.

Complex Arabic translation/grammar, rare terminology, some technical protocol explanations, ambiguous follow-ups and question purposes remain imperfect; failed cases are retained. Source citations provide access to evidence, not proof of correctness. This academic system does not diagnose or prescribe.

Run D:\LabMind\start.bat after restarting Windows. Use Ctrl+F5; the footer identifies v2.2. Private configuration, weights, private/original documents, caches, logs and credentials remain excluded from GitHub.
