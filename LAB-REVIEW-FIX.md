# Laboratory result review fix — 11 December 2026

Scope: the private laboratory-result review feature only. Chat retrieval, shared knowledge, models, administration, ports and database schema were not changed.

## Problem and changes

The previous lab preview used retrieval chunks and expected each result/reference on one line. This missed tests in multi-column PDF tables with wrapped names and references below each result. The old narration reduced within-range results to a generic sentence.

* The owner-authorized PDF preview now reads the original text layer with a dedicated, bounded local Python helper, preserving table alignment. Shared indexing is unchanged.
* A generic block parser pairs primary-column results and units with that column's report references; alternative SI values are not duplicated or mixed. Reference categories remain visible. Patient-specific demographic ranges require a manual selection instead of silently choosing a group.
* Explicit critical flags are preserved. Graph axis letters L/H are not critical flags. Missing/ambiguous references and mismatched units still require review.
* Original report test-count discrepancies are flagged when a count is available. This is not a guarantee that every report layout can be parsed.
* Each supported test now has a visible, source-linked educational explanation, including results within the supplied reference. Unsupported analytes receive only the verified comparison.
* Serum-level names resolve to the correct analyte; urea and BUN remain distinct. HDL protection categories are explicitly described as targets, not diagnoses. No universal ranges or treatment orders are invented.
* The existing local model organizes a larger checked summary. Detailed explanations and numeric classifications appear immediately, even if model narration is unavailable. This remains model-organized approved evidence, not unrestricted medical generation.
* The lab-only layout now includes styled inputs, summary cards, per-test cards, visible relevant findings, Arabic bidirectional isolation for values/ranges, and mobile layouts. Changing an input invalidates the previous analysis.

## Actual validation

* User-supplied private two-page PDF: all 8 tests extracted; all 8 result/unit/reference tuples verified against the original; 8 explanations rendered; no parallel SI duplicates. The supplied target comparison yielded 7 within-reference results and 1 below a report protection target. This is software validation, not a clinical assessment.
* Private-file access: a different authenticated account, including admin, could not preview the owner's report.
* New block-parser/analyte/reference regressions: 19/19.
* Existing numerical, context and privacy checks: 96/96; additional numerical/unit checks: 15/15.
* Actual CSV upload → extraction → review → streamed analysis: 6/6 workflows, including withheld narration for explicit critical flags and incompatible units.
* Browser checks: 23/23 boolean checks, no JavaScript exceptions. Covered Arabic, actual upload, confirmation, model summary, visible per-test cards, numeric isolation, stale-output invalidation, logout and 390/1365px widths.
* The first private-PDF narration took 12.65 seconds on a cold run; the repeated prompt took 0.47 seconds. Four distinct warmed generated workflow responses took 4.27–7.93 seconds, excluding upload/indexing. Checked comparisons and explanations are delivered before model completion. These observations are not a hard latency guarantee.

## Sources and limitations

Original bilingual educational summaries reference:
* https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/
* https://medlineplus.gov/lab-tests/cholesterol-levels/
* https://medlineplus.gov/lab-tests/uric-acid-test/
* https://medlineplus.gov/lab-tests/complete-blood-count-cbc/
* https://medlineplus.gov/lab-tests/liver-function-tests/
* https://medlineplus.gov/lab-tests/tsh-thyroid-stimulating-hormone-test/
* https://www.niddk.nih.gov/health-information/kidney-disease/chronic-kidney-disease-ckd/tests-diagnosis
* https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis
* https://www.nhlbi.nih.gov/health/anemia/iron-deficiency-anemia

Reference ranges must be checked for the actual person. Scanned PDFs without readable text, unusual layouts, unknown units and unsupported analytes may require manual entry or correction. The feature is educational and does not establish diagnoses, guarantee health from an in-range value, prescribe treatment or replace clinician review.

The patient PDF, identifiers, extracted private evidence, credentials and browser screenshots are excluded from Git. Test fixtures committed with this change are synthetic; they are not medical default ranges. Existing shared documents and user records were preserved. Only disposable test uploads were removed and synthetic test accounts disabled.
