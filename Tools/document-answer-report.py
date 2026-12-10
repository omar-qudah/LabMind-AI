"""Report actual tests without publishing the user's uploaded PDF or source passages."""
from pathlib import Path
import json,statistics,math,sys,urllib.request
R=Path(r'D:\LabMind');O=R/'Logs/document-fix'
sys.path.insert(0,str(R/'Project/tests'))
from client import Client
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def score(rows,key='passed'):return {'passed':sum(bool(x.get(key)) for x in rows),'total':len(rows)}
def summary(rows):
 values=sorted(x['elapsedMs'] for x in rows if 'elapsedMs' in x)
 return {'requests':len(values),'meanMs':statistics.mean(values),'medianMs':statistics.median(values),'p95Ms':values[math.ceil(len(values)*.95)-1],'maximumMs':max(values)}
prose=read(O/'prose-results.json');formats=read(O/'generic-format-results.json')
fields=read(R/'Logs/answer-upgrade/file-results.json');subjects=read(R/'Logs/answer-upgrade/file-subjects.json')
unknown=read(R/'Logs/answer-upgrade/unknown-results.json');ui=read(R/'Logs/answer-upgrade/ui-upload.json')
main=read(O/'final-screen/results.json');kb=read(R/'Logs/final-qa/fresh-results.json')
benchmark=read(R/'Logs/answer-upgrade/speed-summary.json')
c=Client();c.bootstrap();docs=c.call('manage/documents');monitor=c.call('manage/monitor');health=json.load(urllib.request.urlopen('http://localhost:5103/api/health'))
snapshot={'health':health,'activeReadySharedDocuments':sum(x['active'] and x['status']=='Ready' for x in docs),'sharedVectors':sum(x['vectors'] for x in docs),'totalVectors':monitor['service']['vectors'],'pendingJobs':monitor['pending']}
results={'release':'LabMind 2.3','date':'2026-12-10','methodology':'Actual API assertions for expected facts and original citation identity; test screens, not an independent universal/clinical accuracy estimate. No question or answer values are imported as knowledge. Private source passages are omitted from this public artifact.',
'tests':{'originalPdfAndUnseenProse':score(prose),'genericDomainSixFormats':score(formats),'previousBilingualFileFieldsAndIsolation':score(fields),'samePassageDifferentSubjects':score(subjects),'existingKnowledge20':score(kb),'unrelatedQuestions':score(unknown),'mainRegressionScreen':score(main),'realBrowserUpload':{'passed':sum(v is True for v in ui.values()),'total':sum(isinstance(v,bool) for v in ui.values())}},
'latency':{'fiveReportedQuestions':summary(prose[:5]),'documentRequests':summary(prose),'genericFormats':summary(formats),'existingKnowledgeBenchmark':benchmark},
'snapshot':snapshot,'proseCases':[{'id':x['id'],'passed':x['passed'],'elapsedMs':x['elapsedMs'],'sourceIdentity':x.get('sourceIdentity')} for x in prose],
'genericSyntheticCases':formats,'subjectSyntheticCases':[{k:v for k,v in x.items() if k!='sources'} for x in subjects]}
(R/'DOCUMENT-ANSWER-RESULTS.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
t=results['tests'];p=results['latency']['fiveReportedQuestions'];b=benchmark['after']
def n(key):x=t[key];return str(x['passed'])+'/'+str(x['total'])
report=f"""# LabMind 2.3 — general document-answer repair

10 December 2026. Built and deployed on the second PC only, D:\\LabMind. Port remains http://localhost:5103. The application, SQL Server, worker and local model remain running.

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
| Original PDF + unseen randomized prose, EN/AR, missing facts and ownership | {n('originalPdfAndUnseenProse')} |
| Different domain across TXT/MD/HTML/DOCX/XLSX/PDF | {n('genericDomainSixFormats')} |
| Existing bilingual field/ownership regressions | {n('previousBilingualFileFieldsAndIsolation')} |
| Different subjects in the same passage | {n('samePassageDifferentSubjects')} |
| Existing knowledge questions | {n('existingKnowledge20')} |
| Unrelated questions rejected | {n('unrelatedQuestions')} |
| Real browser upload → indexing → selected-file answer | {n('realBrowserUpload')} |
| Broad 200-case regression screen | {n('mainRegressionScreen')} |

The user's five reported questions initially produced either no answer or a page heading; all five now return the relevant source sentence. The unseen document uses newly generated identifiers, equipment names, counts and durations. A separate fictional museum guide tests a non-laboratory domain and six actual upload formats. Test fixtures are removed after testing; original files remain.

These are reproducible expected-fact/citation checks, not a guarantee that every possible question about every file is correct. The broad screen includes medical translation/purpose cases with remaining failures. Missing information, ambiguous wording, unsupported languages/phrasing, large document searches and complex tables can still require clarification. Scanned PDFs require readable text/OCR.

## Measured speed

For the five reported questions: mean {p['meanMs']/1000:.3f}s, median {p['medianMs']/1000:.3f}s, p95/maximum {p['maximumMs']/1000:.3f}s. These are completed source-based responses, not a fake typing animation.

Existing knowledge benchmark (same 20 requests): mean {b['meanMs']/1000:.3f}s, median {b['medianMs']/1000:.3f}s, p95 {b['p95Ms']/1000:.3f}s, maximum {b['maxMs']/1000:.3f}s. Cold translations and system load may take longer. Upload extraction/indexing time is separate. Optional Qwen free-form generation remains slower; the original Qwen/E5/OPUS models are unchanged.

## Data and release

Active/Ready shared documents: {snapshot['activeReadySharedDocuments']}; shared vectors: {snapshot['sharedVectors']}; total vectors: {snapshot['totalVectors']}; pending indexing jobs: {snapshot['pendingJobs']}. No new external datasets, model downloads, paid APIs or runtime cloud inference were added.

[Machine-readable results](DOCUMENT-ANSWER-RESULTS.json) omit private original-source passages. Full raw local test evidence stays in D:\\LabMind\\Logs\\document-fix, excluded from GitHub. Public tests contain only synthetic fixtures. Previous quality reports remain historical.

Refresh the browser with Ctrl+F5 and check the v2.3 footer. After a Windows restart, run D:\\LabMind\\start.bat.
"""
(R/'DOCUMENT-ANSWER-REPORT.md').write_text(report,encoding='utf-8')
readme=(R/'README.md').read_text(encoding='utf-8-sig')
intro=f"""## General document-answer repair — v2.3, 10 December 2026

Repaired prose sentence selection for uploaded files and shared page documents, preserving source citations and the existing local models. The five reported PDF questions now select the actual facts instead of headings or empty field matches. This is general source extraction; no handbook answers were hardcoded.

Original/unseen prose checks: **{n('originalPdfAndUnseenProse')}**; another domain across six formats: **{n('genericDomainSixFormats')}**; existing bilingual file checks: **{n('previousBilingualFileFieldsAndIsolation')}**. Reported-question mean: **{p['meanMs']/1000:.2f}s**. These tests do not guarantee universal correctness.

See [the current document repair report](DOCUMENT-ANSWER-REPORT.md) and [actual results](DOCUMENT-ANSWER-RESULTS.json). Running on the second PC in D:\\LabMind at http://localhost:5103. Use Ctrl+F5; footer v2.3.

"""
if '## General document-answer repair' in readme:
 start=readme.index('## General document-answer repair');end=readme.index('## Answer quality update');readme=readme[:start]+readme[end:]
readme=readme.replace('# LabMind AI\n\n','# LabMind AI\n\n'+intro,1)
(R/'README.md').write_text(readme,encoding='utf-8')
print(json.dumps({'tests':t,'latency':results['latency']['fiveReportedQuestions'],'snapshot':snapshot}))
