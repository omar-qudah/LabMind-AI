"""Actual default model answers; synthetic private fixtures, independent expected facts, measured latency."""
import sys,pathlib,json,time,secrets,re,urllib.request
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
R=pathlib.Path(r'D:\LabMind');O=R/'Logs/generation-labs';a=Client();a.bootstrap();c=Client();name='genqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1';did=None;rows=[];labs=[]
a.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic model QA','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me')
def save():(O/'model-quality.json').write_text(json.dumps({'chat':rows,'labs':labs},ensure_ascii=False,indent=2),encoding='utf-8')
try:
 code='NX-'+str(secrets.randbelow(800)+100);service='Relay-'+str(secrets.randbelow(800)+100)
 text='Synthetic training record. The internal facility code is '+code+'. Hematology uses the fictional analyzer PrismCount H8, asset ID FX-512. The middleware service is named '+service+'. The quality review meeting is held every Wednesday at 11:15 AM. This document does not specify patient values.'
 did=c.upload('generated-training.txt',text)[0]['id'];c.wait_doc(did)
 cases=[
 ('ما وظيفة الهيموغلوبين؟','ar','kb',[],['أكسجين|اكسجين']),
 ('ما الذي يقيسه فحص CBC؟','ar','kb',[],['حمراء','بيضاء','صفائح']),
 ('كيف يرتبط C-peptide بإنتاج الإنسولين؟','ar','kb',[],['إنسولين|انسولين','متساوي|متساوية']),
 ('What is the role of hemoglobin?','en','kb',[],['oxygen','red blood']),
 ('What is the facility code?','en','uploads',[did],[code]),
 ('ما رمز المنشأة؟','ar','uploads',[did],[code]),
 ('شو الجهاز المستخدم في قسم الدم؟','ar','uploads',[did],['PrismCount H8']),
 ('ما اسم خدمة middleware؟','ar','uploads',[did],[service]),
 ('When is the quality review meeting?','en','uploads',[did],['Wednesday','11:15']),
 ]
 for q,lang,mode,ids,patterns in cases:
  t=time.perf_counter()
  try:
   d=c.call('chat',{'question':q,'language':lang,'mode':mode,'documentIds':ids})
   body=re.sub(r'^\*\*.*?\*\*\s*','',d['answer'])
   factual=not d['insufficient'] and all(re.search(p,body,re.I) for p in patterns)
   identity=bool(d['sources']) and all(any(x['text']==s['passage'] for x in c.call('documents/'+str(s['documentId'])+'/content')['chunks']) for s in d['sources'])
   rows.append({'question':q,'language':lang,'elapsedMs':(time.perf_counter()-t)*1000,'factScreenPassed':bool(factual),'sourceIdentityPassed':identity,'modelGenerated':d.get('modelGenerated',False),'modelUsed':d.get('modelUsed',False),'answer':d['answer'],'generationReason':d.get('generationReason'),'fallbackReason':d.get('fallbackReason'),'timings':d['timings'],'passed':bool(factual and identity and d.get('modelGenerated'))})
  except Exception as e:rows.append({'question':q,'passed':False,'error':str(e)})
  save();print('CHAT',q,rows[-1]['passed'],rows[-1].get('modelGenerated'),rows[-1].get('answer',rows[-1].get('error')),flush=True)
 for lang in ['ar','en']:
  payload={'rows':[{'name':'Hb','value':'9.8','unit':'g/dL','reference':'12-16'},{'name':'MCV','value':'72','unit':'fL','reference':'80-100'}],'confirmed':True,'age':35,'pregnant':False,'language':lang,'suggestTests':True}
  t=time.perf_counter();req=urllib.request.Request('http://localhost:5103/api/lab-results/analyze/stream',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','X-LabMind':'1'});events=[]
  with c.http.open(req,timeout=240) as res:
   event=''
   for line in res:
    line=line.decode().strip()
    if line.startswith('event: '):event=line[7:]
    if line.startswith('data: '):events.append({'event':event,'clientMs':(time.perf_counter()-t)*1000,'data':json.loads(line[6:])})
  checked=next(x for x in events if x['event']=='checked');done=next(x for x in events if x['event']=='done')
  labs.append({'language':lang,'events':events,'tablePassed':all(r['status']=='low' for r in checked['data']['assessment']['results']),'modelGenerated':done['data'].get('modelGenerated'),'elapsedMs':(time.perf_counter()-t)*1000})
  save();print('LAB',lang,labs[-1]['tablePassed'],done['data'],flush=True)
finally:
 if did:
  try:c.call('documents/'+str(did),method='DELETE')
  except Exception:pass
 a.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
 save();print('GENERATED CHAT',sum(x['passed'] for x in rows),'/',len(rows),'LAB ACCEPTED',sum(bool(x['modelGenerated']) for x in labs),'/',len(labs),flush=True)
