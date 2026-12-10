"""Live document-answer regressions: actual PDF plus unseen randomized prose. Never seed answers."""
import sys,pathlib,json,time,secrets,re,urllib.error,statistics
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
R=pathlib.Path(r'D:\LabMind');O=R/'Logs/document-fix';O.mkdir(exist_ok=True)
admin=Client();admin.bootstrap();owner=Client();other=Client();users=[];uploads=[];rows=[]
def check(label,q,expected,client,ids=None,lang='en',mode='uploads',negative=False):
 t=time.perf_counter()
 try:
  d=client.call('chat',{'question':q,'documentIds':ids or [],'mode':mode,'language':lang,'answerStyle':'evidence'})
  body=re.sub(r'^\*\*.*?\*\*\s*','',d['answer'])
  ok=d['insufficient'] and not d['sources'] if negative else not d['insufficient'] and all(re.search(p,body,re.I) for p in expected)
  identity=all(any(x['text']==s['passage'] and x.get('page')==s.get('page') for x in client.call('documents/'+str(s['documentId'])+'/content')['chunks']) for s in d['sources'])
  rows.append({'id':label,'question':q,'language':lang,'answer':d['answer'],'passed':bool(ok and identity),'insufficient':d['insufficient'],'expectedPatterns':expected,'elapsedMs':(time.perf_counter()-t)*1000,'sources':d['sources'],'sourceIdentity':identity})
 except Exception as e:rows.append({'id':label,'question':q,'passed':False,'error':str(e),'elapsedMs':(time.perf_counter()-t)*1000})
 (O/'prose-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print(label,rows[-1]['passed'],rows[-1].get('answer',rows[-1].get('error')),flush=True)
try:
 docs=admin.call('documents');pdf=next(x['id'] for x in docs if x['title']=='LabMind_Demo_Laboratory_Handbook.pdf')
 cases=[
 ('What is the laboratory facility code?',['NCL-742']),
 ('Which analyzer is used in the hematology department?',['CedarCell H7']),
 ('When is the weekly quality review meeting?',['Tuesday','10:30']),
 ('What is the turnaround time target for Clinical Chemistry?',['55 minutes']),
 ('What is the name of the middleware service?',['Bridge-17']),
 ('What is the project code?',['ORBIT-29']),
 ('Who is the project coordinator?',['Lina Haddad']),
 ('Which analyzer does Clinical Chemistry use?',['CedarChem C4']),
 ('Which analyzer does Microbiology use?',['CedarCulture M2']),
 ('What is the backup retention period?',['21 days']),
 ('What form is used for interface failure incidents?',['IT-06']),
 ('When is the database backed up?',['Thursday','5:30']),
 ('What is the backup verification checklist code?',['BK-09']),
 ('What is the quality review form code?',['QF-18']),
 ('What are the laboratory operating hours?',['8:00 AM','6:00 PM']),
 ('What are the technical support hours?',['9:00 AM','4:00 PM']),
 ('How many synthetic sample records are in the training environment?',['48']),
 ('What is the LIS called?',['CedarLink']),
 ('What messages does the interface use?',['HL7']),
 ('What access do Viewers have?',['read-only']),
 ]
 for i,(q,patterns) in enumerate(cases):check('pdf-en-'+str(i+1),q,patterns,admin,[pdf])
 for i,(q,patterns) in enumerate([
 ('شو رمز المنشأة؟',['NCL-742']),
 ('شو الجهاز المستخدم في قسم الدم؟',['CedarCell H7']),
 ('متى اجتماع مراجعة الجودة الأسبوعي؟',['الثلاثاء','10:30']),
 ('ما اسم خدمة middleware؟',['Bridge-17']),
 ('كم مدة الاحتفاظ بالنسخ الاحتياطية؟',['21']),
 ('من هو منسق المشروع؟',['Lina Haddad']),
 ('ما كود المشروع؟',['ORBIT-29']),
 ('ما مدة الانجاز المستهدفة للكيمياء؟',['55']),
 ]):check('pdf-ar-'+str(i+1),q,patterns,admin,[pdf],lang='ar')
 for q in ['What are employee salaries?','What is the reagent price?','What is the facility phone number?','What is the reference range for patient glucose?']:
  check('pdf-absent-'+str(len(rows)),q,[],admin,[pdf],negative=True)
 # New private prose with fresh values and names; same-value false positives cannot pass.
 pw=secrets.token_urlsafe(20)+'Aa1';nonce=secrets.token_hex(4)
 for c,suffix in [(owner,'a'),(other,'b')]:
  name='proseqa_'+nonce+suffix;admin.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic prose QA','email':name+'@example.invalid'});c.login(name,pw);users.append(c.call('auth/me'))
 facility='RDL-'+str(secrets.randbelow(800)+100);project='SPIN-'+str(secrets.randbelow(800)+100);service='Relay-'+str(secrets.randbelow(800)+100);analyzer='PrismCount '+str(secrets.randbelow(80)+10);days=secrets.randbelow(35)+12;minutes=secrets.randbelow(60)+30
 paragraphs=[
 'SYNTHETIC TRAINING MANUAL\n\nIdentity and equipment\n\nThis invented facility has a facility code of '+facility+'. The Hematology department uses the fictional analyzer '+analyzer+', asset ID FX-589. The project coordinator is Nora Salim. The project code is '+project+'.',
 'QUALITY AND OPERATIONS\n\nThe weekly quality review meeting is held every Monday at 11:45 AM. The training target is '+str(minutes)+' minutes for Clinical Chemistry. Synthetic backups are retained for '+str(days)+' days.',
 'DIGITAL SYSTEMS\n\nThe interface receives demonstration messages through a middleware service named '+service+'. The laboratory uses HL7 messages. The fictional manual does not specify reagent prices or employee salaries.'
 ]
 did=owner.upload('unseen-prose-'+nonce+'.txt','\n\n'.join(paragraphs))[0]['id'];uploads.append(did);owner.wait_doc(did)
 tests=[
 ('What is the facility code?',[facility]),('Which analyzer is used in Hematology?',[analyzer]),
 ('What is the project code?',[project]),('Who is the project coordinator?',['Nora Salim']),
 ('When is the weekly quality review meeting?',['Monday','11:45']),
 ('What is the turnaround target for Clinical Chemistry?',[str(minutes)]),
 ('What is the middleware service called?',[service]),('How long are backups retained?',[str(days)]),
 ('What messaging standard does the laboratory use?',['HL7']),
 ]
 for i,(q,patterns) in enumerate(tests):check('random-en-'+str(i+1),q,patterns,owner,[did])
 for i,(q,patterns) in enumerate(tests[:7]):check('random-unselected-'+str(i+1),q,patterns,owner)
 for i,(q,patterns) in enumerate([('ما رمز المنشأة؟',[facility]),('شو الجهاز المستخدم في قسم الدم؟',[analyzer]),('متى اجتماع مراجعة الجودة الأسبوعي؟',['11:45']),('ما اسم خدمة middleware؟',[service])]):
  check('random-ar-'+str(i+1),q,patterns,owner,[did],lang='ar')
 for q in ['What are employee salaries?','What is the facility phone number?','What is the middleware password?']:
  check('random-absent-'+str(len(rows)),q,[],owner,[did],negative=True)
 check('other-owner-selection','What is the facility code?',[],other,[did],negative=True)
 check('kb-excludes-private','What is the facility code?',[],owner,[did],mode='kb',negative=True)
finally:
 for did in uploads:
  try:owner.call('documents/'+str(did),method='DELETE')
  except Exception:pass
 for u in users:
  try:admin.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
  except Exception:pass
 print('PROSE',sum(x['passed'] for x in rows),'/',len(rows),flush=True)
