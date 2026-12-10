# LabMind AI 3.0: model-organized evidence and laboratory results

Implemented on the second computer in D:\LabMind on 10 December 2026. Application: http://localhost:5103. Refresh with Ctrl+F5; footer shows v3.0. All project/model/runtime files remain on that computer.

## What changed
Default chat now runs the resident local Qwen3-1.7B Q4_K_M model after retrieval, purpose selection, and Arabic/English evidence preparation. The model chooses an ordering of complete approved clauses. A decoding grammar permits only those full clauses; the server validates the entire returned text and attaches source citations. This is actual constrained model inference, not unrestricted paraphrasing or clinical reasoning. It avoids the incorrect medical relationships observed during exploratory free generation. Selected uploaded files use the same general path as shared knowledge; no demonstration-handbook answers were inserted.

Answers can include additional source sentences, up to eight clauses and a 240-token response budget. Whole clauses that exceed the budget are omitted, never cut midway. Missing evidence and failed generation remain clearly labeled source fallbacks. The extractive mode remains selectable.

The new Laboratory results view defaults to Arabic and supports editable manual rows, pasted tables, or a user's own indexed private report. CSV, pipe/tab tables and conservative text-PDF lines are parsed into a preview. Users must confirm the extracted values, units and applicable report ranges. Missing, ambiguous, mismatched or duplicate data remain unassessed instead of receiving invented ranges.

Numeric and qualitative comparison is deterministic; the model cannot change the result table. Low/high/within-range classification uses the supplied report reference, not universal thresholds. The checked table is displayed immediately, before model inference. The model produces a short approved overview; expandable source-linked notes retain the fuller relationships and conditional follow-up discussion.

Limited educational relationship rules cover low hemoglobin with low MCV, elevated creatinine/low eGFR, and elevated glucose/HbA1c. Optional follow-up discussion requires confirmed adult/nonpregnant context. Suggestions are clinician discussion points, not diagnoses, prescriptions or automatic test orders. An explicitly reported critical flag stops automated narration and displays a clinical-review notice; the software does not invent panic thresholds.

Uploaded reports stay private. Preview authorization requires ownership even for administrators and does not treat the shared KB as a personal report. The lab endpoints do not save submitted result rows to conversations. Logout and expired authentication clear the laboratory view; language changes cancel the previous narration. Existing document retention rules still apply to uploaded files.

## Actual verification
Machine-readable answers, source checks and timings: [MODEL-LAB-RESULTS.json](MODEL-LAB-RESULTS.json).

- Laboratory parsing, arithmetic boundaries, interval/qualitative handling, units, confirmation, clinical-rule guards and ownership: 96/96 automated checks.
- Actual model chat: 9/9 targeted fact/source-identity screens passed: four KB questions and five questions on a newly uploaded synthetic document, in Arabic and English. Completion times were 1.83–6.76 seconds, sequentially on a warm system.
- Laboratory generated overview: Arabic 6.28 seconds, English 7.07 seconds. Server checked-table times were 12.02 ms and 0.53 ms respectively. These are two synthetic examples, not a workload latency guarantee.
- Laboratory browser workflow: 18/18 checks, including actual private report upload, review/confirmation, verified table before model explanation, Arabic RTL, mobile layout and clearing data on logout.
- Existing bilingual file/ownership regression: 40/40; additional file-subject regression: 6/6; unrelated-question checks: 10/10. Existing administration/browser checks: 18/18, using the new model-default expectation. Both unconfirmed-input and explicit-critical-flag streaming guards passed without calling the model.

These pass counts are specific automated checks, not a general correctness percentage. Historical broad medical acceptance did not pass; the older reports remain available and are not overwritten by this narrower evaluation.

## Performance choices and limits
The user accepted a 10-second target with correctness prioritized. Shorter model overviews plus immediate checked tables reduced the previous laboratory narration from 26.10s Arabic/15.47s English to the measured times above. Chat probes before the final warm run included a 12.19s Arabic CBC answer. Cold startup, longer evidence, model queues, translation and CPU contention can exceed ten seconds. No fake typing, fabricated cache timing or hard ten-second promise is used.

The model is constrained to evidence clauses, not an unrestricted intelligent diagnostic assistant. Answer relevance still depends on retrieval, source-purpose selection and Arabic translation quality. More sources do not establish medical truth. Nine chat cases cannot establish excellent broad medical accuracy.

Scanned/image-only reports and difficult multi-column layouts may require manual entry or external OCR; OCR was not added. Review every extracted row and select a range appropriate to the person, specimen and assay. No unit conversion, pediatric/pregnancy range inference, treatment advice, or broad disease diagnosis is implemented. Within-range does not prove health and outside-range does not prove disease.

## Sources and data preservation
No new model, external dataset, package or copied clinical textbook was introduced. All 209 original active shared documents remain Ready with 2,292 shared chunks. Original database records, ports, architecture and resident models were retained. Test uploads are synthetic and removed after tests; test accounts are disabled. Raw private reports and screenshots stay outside the repository.

Educational rule provenance, with original concise summaries rather than reproduced passages:
- [MedlinePlus: understanding lab results](https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/)
- [NHLBI: iron-deficiency anemia](https://www.nhlbi.nih.gov/health/anemia/iron-deficiency-anemia)
- [NIDDK: kidney tests and diagnosis](https://www.niddk.nih.gov/health-information/kidney-disease/chronic-kidney-disease-ckd/tests-diagnosis)
- [NIDDK: diabetes tests and diagnosis](https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis)

See Project/lab-analysis-sources.json for rule/source mapping. Existing source licenses and attribution remain unchanged.

## Reproduce on the configured computer
Run start.bat from D:\LabMind, then open localhost:5103. Startup warms actual local services and the model prompt. It creates no fake user conversations or performance statistics.

Run the test scripts in Project/tests using D:\LabMind\Python\python.exe -X utf8:
lab-results-checks.py, generated-answer-quality.py, lab-results-ui.py, ui-language-admin.py, answer-upgrade-files.py, file-subject-regressions.py, and answer-upgrade-unknown.py. Credentials are read from private local configuration by the existing test helper; never copy that configuration to GitHub. Logs and browser images remain under D:\LabMind\Logs.
