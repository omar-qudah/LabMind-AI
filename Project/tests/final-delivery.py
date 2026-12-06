import sys,pathlib,json,time,urllib.error
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');f=json.loads((R/'Logs/qa-fixture.json').read_text());admin=Client();admin.bootstrap();a=Client();a.login(f['name'],f['password']);out={};o=admin.call('manage/settings');q='what inventory code does the ZX-47 training instrument use?'
try:
 for mode in ['hybrid','semantic','keyword']:
  cfg=dict(o,mode=mode,minimumSemantic=.95);admin.call('manage/settings',cfg,'PUT')
  d=a.call('chat',{'question':q,'mode':'uploads','answerStyle':'evidence','documentIds':[f['documentId']]})
  out[mode]={'hasEvidence':bool(d['sources']),'containsExactCode':f['marker'] in d['answer']}
finally:admin.call('manage/settings',o,'PUT')
out['lexicalOnlyEvidenceHandled']=out['hybrid']['containsExactCode'] and out['keyword']['containsExactCode'] and not out['semantic']['hasEvidence']
t=time.perf_counter();d=a.call('chat',{'question':q,'mode':'uploads','answerStyle':'generated','language':'en','documentIds':[f['documentId']]});out['finalGeneration']={'totalMs':(time.perf_counter()-t)*1000,'firstTokenMs':d['firstTokenMs'],'timings':d['timings'],'correctFixtureCode':f['marker'] in d['answer'],'citationOwnerCorrect':len(d['sources'])==1 and d['sources'][0]['documentId']==f['documentId'],'answerStyle':d['answerStyle']}
# Literal quotation and citation-record checks on the independent 10-case source benchmark.
data=json.loads((R/'Logs/performance-source.json').read_text(encoding='utf-8'));literal=True;count=0
for row in data['results']:
 d=row.get('response',{});sources=d.get('sources',[])
 for source in sources:
  count+=1;literal=literal and ('**'+source['title']+'** ['+str(source['number'])+']') in d['answer']
 for line in d.get('answer','').splitlines():
  if line.startswith('> ') and line[2:].strip():literal=literal and any(' '.join(line[2:].split()) in ' '.join(s['passage'].split()) for s in sources)
out['sourceCitationAndLiteralChecks']={'passed':literal,'sourceRecordsChecked':count,'note':'Indexed-passage fidelity and record linkage; not independent clinical validation.'}
(R/'Logs/final-delivery-checks.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
