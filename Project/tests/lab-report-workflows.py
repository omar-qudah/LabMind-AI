"""Actual private CSV upload -> extraction preview -> user confirmation -> checked table -> model narration.
Synthetic values/ranges are fixtures, never medical defaults."""
import sys,pathlib,json,secrets,time,urllib.request
R=pathlib.Path('D:/LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
O=R/'Logs/comprehensive-v3/final';O.mkdir(parents=True,exist_ok=True)
a=Client();a.bootstrap();c=Client();user=None;docs=[];out=[]
def analyze(payload):
 req=urllib.request.Request('http://localhost:5103/api/lab-results/analyze/stream',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','X-LabMind':'1'})
 t=time.perf_counter();events=[];event=''
 with c.http.open(req,timeout=240) as res:
  for line in res:
   line=line.decode().strip()
   if line.startswith('event: '):event=line[7:]
   if line.startswith('data: '):events.append({'event':event,'clientMs':(time.perf_counter()-t)*1000,'data':json.loads(line[6:])})
 return events
cases=[
 ('red-cell','ar','Test,Result,Unit,Reference\nHb,9.8,g/dL,12-16\nMCV,72,fL,80-100\nFerritin,8,ng/mL,15-150',['low','low','low'],'red-cell-pattern',True),
 ('kidney','ar','Test|Result|Unit|Reference\nCreatinine|2.1|mg/dL|0.7-1.3\neGFR|45|mL/min/1.73m2|>=60',['high','low'],'kidney-pattern',True),
 ('glucose','en','Test,Result,Unit,Reference\nGlucose,180,mg/dL,70-99\nHbA1c,8,%,4-5.6',['high','high'],'glycemia-pattern',True),
 ('within','ar','الفحص|النتيجة|الوحدة|المدى المرجعي\nHb|14|g/dL|12-16\nMCV|90|fL|80-100',['within','within'],None,True),
 ('unit-review','ar','Test,Result,Unit,Reference,ReferenceUnit\nSynthetic,7,mIU/L,5-10,MIU/L',['unassessed'],None,False),
 ('critical','en','Test,Result,Unit,Reference,Critical\nSynthetic,7,mg/L,5-10,critical',['within'],None,False)]
try:
 name='labflow_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
 a.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic lab workflow audit','email':name+'@example.invalid'});c.login(name,pw);user=c.call('auth/me')
 for id,lang,text,statuses,relation,model in cases:
  did=c.upload('synthetic-'+id+'.csv',text)[0]['id'];docs.append(did);c.wait_doc(did)
  preview=c.call('lab-results/preview',{'documentId':did})['preview'];events=analyze({'rows':preview['rows'],'confirmed':True,'language':lang,'age':35,'pregnant':False,'suggestTests':True})
  checked=next(x for x in events if x['event']=='checked');done=next(x for x in events if x['event']=='done')
  assessment=checked['data']['assessment'];actual=[x['status'] for x in assessment['results']]
  checks={'parsedCount':len(actual)==len(statuses),'classifications':actual==statuses,'modelBehavior':done['data']['modelGenerated']==model,'tableFirst':events[0]['event']=='checked','relationship':any(x['id']==relation for x in assessment['relationships']) if relation else not assessment['relationships']}
  if id=='red-cell':checks['existingFerritinNotReordered']=not assessment['followUp']
  if id=='critical':checks['criticalNoticeAndNoNarration']=bool(assessment['urgent']) and done['data']['reason']=='critical-review'
  if model:checks['correctLanguage']=any('\u0600'<=ch<='\u06ff' for ch in done['data'].get('answer','')) if lang=='ar' else not any('\u0600'<=ch<='\u06ff' for ch in done['data'].get('answer',''))
  out.append({'id':id,'language':lang,'checks':checks,'passed':all(checks.values()),'events':events})
  (O/'lab-workflows.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
  print(id,out[-1]['passed'],done['clientMs'],done['data'].get('answer',done['data'].get('reason')),flush=True)
finally:
 for did in docs:
  try:c.call('documents/'+str(did),method='DELETE')
  except Exception:pass
 if user:a.call('manage/users/'+str(user['id']),{'fullName':user['fullName'],'email':user['email'],'enabled':False,'role':'User'},'PUT')
 print('REPORT_WORKFLOWS',sum(x['passed'] for x in out),'/',len(out),flush=True)
