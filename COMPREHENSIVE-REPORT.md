# LabMind AI 3.1 — comprehensive test and improvement report

Implemented on the second computer in D:\LabMind. Open http://localhost:5103 and refresh with Ctrl+F5; footer v3.1. Audit date: 10 December 2026.

Knowledge completeness improved substantially, and the tested upload/laboratory workflows pass. This does not establish that every possible question will be answered correctly. The 95/100 result is an agent-reviewed development/regression set, not clinical validation or untouched independent accuracy. Original novel-question failures are retained.

## Actual results

| Area | Before | After |
|---|---:|---:|
| Knowledge: fully correct against source and requested purpose | 61/100 | 95/100 |
| Knowledge: partial answers | 17/100 | 4/100 |
| Knowledge: incorrect/wrong-purpose answers | 8/100 | 0/100 in this set |
| Knowledge: no accepted answer | 14/100 | 1/100 |
| Answerable private-file questions, six formats | 18/24 | 24/24 |
| Unsupported private-file facts correctly refused | 6/6 | 6/6 |
| Conversation topical consistency, four two-turn sequences | 6/8 turns | 8/8 turns |
| Out-of-domain questions correctly refused | 8/8 | 8/8 |
| Existing laboratory arithmetic/parser/context/ownership checks | 96/96 original checks | 96/96 corrected checks |
| Additional independent laboratory edges | 5/8 initial probes | 15/15 expanded checks |
| Private report upload, preview, confirmation, table and narration workflows | — | 6/6 |
| Laboratory browser checks | — | 18/18 |
| Administration/login/responsive browser checks | — | 18/18 |
| Separate generic-domain upload-format regression | — | 18/18 |

The original unit-folding test incorrectly accepted a changed SI prefix. It was corrected, and independent milli/mega mismatch checks now require review. Passing the original 96 cases did not establish universal correctness.

The knowledge set covers 50 topics with 50 Arabic and 50 English questions: hematology, chemistry, microbiology, immunology, hormones, urinalysis, coagulation, liver/kidney tests, preparation, quality, calibration, biosafety, laboratory information systems and reference ranges. It does not test every document.

A complete run made 146 chat requests; a later knowledge/context/unknown rerun made 116. The 30 file cases were already passing. Narrow later production-location/nutrition changes were checked separately. Interrupted exploratory runs are excluded. Source presence and keyword matches were not treated as complete factual correctness.

## Novel wording and generalization

Twelve new questions initially passed 8/12 keyword screens, but only 7/12 were semantically complete: the screen missed an electrolyte/electrolysis mistranslation. After general terminology, purpose and ownership fixes, all twelve passed on retest.

A later six-question set initially passed 4/6. It exposed a producer-location question answered with a transport function and a calcium question answered with blood-test information. Location recognition was corrected. Missing nutrition coverage was supplied from an official government summary; its Arabic source rendering was checked. All six passed after repair.

Post-fix 12/12 and 6/6 results are regression results, not untouched independent validation. Broad generalization remains unproven. Evaluation prompts and answers were not seeded into shared knowledge. Topical context consistency also does not ensure richer follow-ups; some requests for more detail repeat earlier content.

## Implementation

Topic resolution prioritizes explicit tests/identifiers and separates general concepts, urine tests, laboratory resources and nutrition. Purpose recognition handles definitions, measurements, functions, production locations, causes, comparisons, requested list counts, result polarity and common Jordanian expressions.

Source selection retains the requested subject/facets and required antecedents, excludes source-question headings as answers, reads inline lists with their stated cardinality, and compares actual concept definitions. Optional untranslatable detail can be omitted while retaining a separately translatable primary answer.

PDF extraction uses native text order instead of a whitespace grid that merged columns. The existing CLIA brochure and IQCP workbook were reindexed. HTML list boundaries were preserved and the insulin document reindexed. Original downloaded files were not changed.

Arabic terminology and transparent source-clause rules preserve scientific subjects, actions, negations, identifiers and units. Personal historical result questions cannot be answered from shared educational sources; a private report is requested.

Numeric comparison preserves SI prefix case, accepts .5-style decimals and scientific intervals, and leaves ambiguous ranges, different units, duplicate analytes and missing confirmation unassessed.

## Model role and measured speed

The existing local Qwen3-1.7B Q4_K_M remains. No model, external AI API or package was added.

The model receives approved evidence and returns a constrained clause-order index. The server renders those clauses and citations. This avoids decoding every source word and prevents new clinical claims. It is model-organized extractive evidence, not unrestricted medical prose or diagnosis. generationMode declares model-ordered-evidence. The compatibility field modelGenerated means an accepted model plan contributed; it does not mean every displayed word was freely written by the LLM.

Only public-source translations share public cache scope. Private scopes retain ownership identifiers; keys include source text/hash and rule revision. There is no fake typing or fabricated timing. First-token metrics describe the internal ordering decision, not a visible narrated token stream.

The UI names this mode. Temperature, visible-token streaming and the legacy context setting remain stored for compatibility and are read-only. Retrieval settings and complete-clause answer content budgets remain available.

| Answered requests | Mean | p95 | Maximum |
|---|---:|---:|---:|
| Knowledge before, 86 answered cases | 9.01s | 19.30s | 26.90s |
| Knowledge after, 99 answered cases | 3.94s | 7.31s | 9.26s |
| Uploaded files, 24 answerable cases | 1.99s | 3.66s | 3.78s |
| Laboratory overviews, four generated cases | 3.77s | 4.19s | 4.19s |

For the same 85 questions answered both times, means were 9.00s before and 4.08s after. The checked lab table is emitted before inference. Two other report workflows correctly avoid the model: incompatible units and an explicitly critical flag.

Measurements are sequential on the existing CPU computer. Upload/indexing is excluded; the chat harness includes a small source-identity verification overhead. A separate cold translation took 18.76s. Ten seconds is a target, not a guarantee under cold start, larger input, queues or CPU load.

## Data preservation and actual external import

All 209 original active shared documents remain Ready. One government health-topic summary was added: 210 shared Ready documents now. SQL has 2,295 shared chunk rows, including citation-preserved historical rows; this is not asserted to equal the public vector count.

Stored file hashes match downloaded bytes for the three reindexed documents and the new summary. Earlier extraction snapshots and the original manifest were archived under Logs/comprehensive-v3. Normal indexing updates derived chunks; original source files/document records remain.

New source: [Calcium — MedlinePlus health-topic summary](https://medlineplus.gov/calcium.html). The [NLM reuse policy](https://medlineplus.gov/about/using/usingcontent/) permits public-domain health-topic summary reuse. Attribution: Source: MedlinePlus, National Library of Medicine.

Original download: 100,138 bytes. Imported summary HTML: 4,412 bytes. One original summary record, one imported document, zero rejected summary records, four indexed chunks. Third-party article/link collections, images, logos and linked encyclopedia/journal pages were excluded.

See [import provenance](Project/knowledge-imports/calcium-summary.json) and Tools/import-calcium-summary.py. The importer transaction was limited to this source; the complete previous manifest was restored with the new record appended. Nutrition scope does not replace explicitly requested blood/urine tests; calcium blood-test routing was checked in both languages.

Synthetic fixtures were removed and synthetic accounts disabled. Ordinary test requests may remain in audit/conversation/metric records, including admin smoke probes. No real patient report is published. Pre-existing Presentation-Materials files were untouched and excluded from the commit.

## Remaining limitations

Four knowledge cases remain partial: the bacterial nitrite mechanism in both languages, English ALT name expansion, and the Arabic reason for prior risk assessment. The Arabic calibration comparison still has no accepted translation; original English evidence remains accessible.

Some Arabic grammar/rare terminology remain imperfect. An additional English nutrition routing probe returned the bone role while omitting requested teeth detail; routing was not counted as full semantic completeness.

Scans, difficult columns, uncommon tables and multiple patient reference groups may need manual entry/correction. OCR was not added. Laboratory interpretation uses confirmed report references and limited educational relationships/conditional clinician-discussion suggestions. It does not supply universal normal ranges, diagnose or prescribe.

## Reproduce

Run start.bat from D:\LabMind. Tests in Project/tests: comprehensive-v3.py, unseen-v3.py, final-blind-v3.py, lab-results-checks.py, lab-extra-v3.py, lab-report-workflows.py, lab-results-ui.py, ui-language-admin.py, document-format-prose.py and source-clause-tests.py. Use D:\LabMind\Python\python.exe -X utf8. Helpers read private local credentials; never commit private configuration.

Tools/import-calcium-summary.py reproduces the government-summary import without seeding FAQ/evaluation answers.

See [actual results](COMPREHENSIVE-RESULTS.json) and [case index](COMPREHENSIVE-CASES.md). Full logs, source snapshots and browser images remain privately under D:\LabMind\Logs\comprehensive-v3.
