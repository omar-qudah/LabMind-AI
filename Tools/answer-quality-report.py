"""Create the release report from actual logs; no estimated accuracy."""
from pathlib import Path
import json
R=Path(r'D:\LabMind');O=R/'Logs/answer-upgrade';B=O/'before';Q=R/'Logs/final-qa'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def count(rows,key='passed'):return str(sum(bool(x.get(key)) for x in rows))+'/'+str(len(rows))
def checks(d):return str(sum(v is True for v in d.values()))+'/'+str(sum(isinstance(v,bool) for v in d.values()))
main=read(Q/'results.json');fresh=read(Q/'fresh-results.json');hold=read(Q/'holdout-results.json');files=read(O/'file-results.json')
review=read(O/'source-review.json');holdreview=read(O/'holdout-source-review.json')
speed=read(O/'speed-summary.json');snapshot=read(O/'final-snapshot.json')
ui=read(R/'Logs/ui-polish.json');admin=read(R/'Logs/ui-upgrade.json');uploadui=read(O/'ui-upload.json')
groups={g:count([x for x in main if x['group']==g]) for g in sorted({x['group'] for x in main})}
unknown=read(O/'unknown-results.json');clauses=read(O/'clause-tests.json');subjects=read(O/'file-subjects.json');generated=read(Q/'generated.json')
data={'release':'LabMind 2.2','date':'2026-12-07','methodology':'Fact/source screens are separate from agent source review. Medical questions are development/regression cases, not untouched clinical validation. File values are randomized at runtime and never imported as knowledge.',
'before':{'mainAutomated':count(read(B/'results.json')),'sourceReview20':count(read(B/'fresh-source-review.json'),'fullyCorrect'),'sourceReview60':count(read(B/'holdout-source-review.json'),'fullyCorrect')},
'after':{'mainAutomated':count(main),'groups':groups,'freshAutomated':count(fresh),'additionalAutomated':count(hold),'sourceReview20':count(review,'fullyCorrect'),'sourceReview60':count(holdreview,'fullyCorrect'),'fileChecks':count(files),'interface':checks(ui),'administration':checks(admin),'realBrowserUpload':checks(uploadui),'unrelated':count(unknown),'sourceClauses':count(clauses),'fileSubjects':count(subjects)},
'speed':speed,'snapshot':snapshot,'sourceReview20':review,'sourceReview60':holdreview,'mainCases':main,'additionalCases':hold,'randomFileCases':files,'unrelatedQuestions':unknown,'sourceClauseRegressions':clauses,'fileSubjectRegressions':subjects,'generatedProbes':generated,'realBrowserUpload':uploadui}
(R/'ANSWER-QUALITY-RESULTS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
before=speed['before'];after=speed['after'];allreview=review+holdreview
report=f"""# LabMind AI 2.2 — answer quality and speed

7 December 2026. Implemented and tested on the second PC only, in D:\\LabMind. Localhost remains http://localhost:5103.

## Actual before/after results

| Check | Previous release | Current release |
|---|---:|---:|
| Main automated fact/source/behavior screen | {data['before']['mainAutomated']} | {count(main)} |
| Agent source review: 20 medical questions | {data['before']['sourceReview20']} | {count(review,'fullyCorrect')} |
| Agent source review: additional 60 questions | {data['before']['sourceReview60']} | {count(holdreview,'fullyCorrect')} |
| Random private-file/ownership checks | New test | {count(files)} |
| Real browser upload/index/select/ask | New test | {checks(uploadui)} |
| Interface regressions | 24/24 | {checks(ui)} |
| Administration regressions | 18/18 | {checks(admin)} |

Same-passage subject-selection regressions (microscope versus hemoglobin, bilingual): **{count(subjects)}**.

Combined source review: **{count(allreview,'fullyCorrect')}**. Actual answers were checked for the requested fact/purpose, source fidelity and incorrect added claims. This is agent review, not clinician validation. The 80 medical cases were used during development and are regression cases; they do not establish independent population accuracy. Pattern matches can pass wrong-purpose answers or facts appearing only in headings. Automated screens are not medical accuracy.

Main breakdown: {', '.join(g+': '+v for g,v in groups.items())}.

[Actual answers, citations and verdicts](ANSWER-QUALITY-RESULTS.json) retain failures. The previous [QA report](QA-Report.md) remains historical.

Unrelated-question fallbacks: {count(unknown)}. Source-clause number/negation/relationship regressions: {count(clauses)}.

## Same 20 source requests: measured speed

Resident models were warm. The same ten English/Arabic questions were each sent twice with a new test user. No heavy test ran concurrently.

| Metric | Previous | Current |
|---|---:|---:|
| Mean | {before['meanMs']/1000:.3f}s | {after['meanMs']/1000:.3f}s |
| Median | {before['medianMs']/1000:.3f}s | {after['medianMs']/1000:.3f}s |
| p95, nearest rank | {before['p95Ms']/1000:.3f}s | {after['p95Ms']/1000:.3f}s |
| Maximum | {before['maxMs']/1000:.3f}s | {after['maxMs']/1000:.3f}s |

Current first-pass mean: {speed['firstPass']['meanMs']/1000:.3f}s; repeated mean: {speed['repeated']['meanMs']/1000:.3f}s. This measured sample is not a universal five-second guarantee. Initial upload extraction/indexing is separate from question latency. The unchanged optional Qwen model averaged {sum(x['elapsedMs'] for x in generated)/len(generated)/1000:.2f}s across {len(generated)} separately executed probes, with mean server first token {sum(x['result']['firstTokenMs'] for x in generated)/len(generated)/1000:.2f}s. Generated answers remain slower; no five-second generation claim is made.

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

Original active/Ready KB documents: {snapshot['activeReadyKnowledgeDocuments']}; shared vectors: {snapshot['vectorSumKnowledge']}; total after test cleanup: {snapshot['totalVectors']}. Existing knowledge and source URLs/licenses remain. No new external QA dataset was added for this update. Existing database knowledge was not deleted.

Complex Arabic translation/grammar, rare terminology, some technical protocol explanations, ambiguous follow-ups and question purposes remain imperfect; failed cases are retained. Source citations provide access to evidence, not proof of correctness. This academic system does not diagnose or prescribe.

Run D:\\LabMind\\start.bat after restarting Windows. Use Ctrl+F5; the footer identifies v2.2. Private configuration, weights, private/original documents, caches, logs and credentials remain excluded from GitHub.
"""
(R/'ANSWER-QUALITY-REPORT.md').write_text(report,encoding='utf-8')
readme=(R/'README.md').read_text(encoding='utf-8-sig').replace('## Final QA audit','## Historical QA audit',1)
intro=f"""## Answer quality update — v2.2, 7 December 2026

Implemented on the second PC in D:\\LabMind. Open **http://localhost:5103** and use Ctrl+F5. Original models, ports, UI and database knowledge remain.

Source-purpose selection, Arabic topic normalization, terminology, conversation context and uploaded-file scope were improved. Uploading selects new files and waits for real indexing. Random private-file/ownership checks: **{count(files)}**.

Same 20 source requests: mean **{after['meanMs']/1000:.2f}s** (previous {before['meanMs']/1000:.2f}s), p95 {after['p95Ms']/1000:.2f}s, maximum {after['maxMs']/1000:.2f}s. Optional generation remains slower.

Agent source review: **{count(allreview,'fullyCorrect')}** across 80 development/regression questions; main automated screen **{count(main)}**. These are not clinical validation or an independent accuracy guarantee; minor grammar/transliteration differences were not counted as factual errors. See [the current report](ANSWER-QUALITY-REPORT.md) and [actual answers/verdicts](ANSWER-QUALITY-RESULTS.json). Historical results below describe the previous release.

"""
if '## Answer quality update' in readme:
 a=readme.index('## Answer quality update');b=readme.index('## Historical QA audit');readme=readme[:a]+readme[b:]
readme=readme.replace('# LabMind AI\n\n','# LabMind AI\n\n'+intro,1)
(R/'README.md').write_text(readme,encoding='utf-8')
print(json.dumps(data['after']),json.dumps(speed))
