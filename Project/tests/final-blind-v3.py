"""New wording/negative holdout; never imported or used to seed answers."""
import sys,pathlib,secrets,json,time,re
R=pathlib.Path('D:/LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
O=R/'Logs/comprehensive-v3/final-blind';O.mkdir(parents=True,exist_ok=True)
a=Client();a.bootstrap();c=Client();rows=[];u=None
cases=[
('albumin-en', "Where is most of the body's albumin produced?",'en',['liver'],False),
('calcium-ar','ليش بنحتاج الكالسيوم للعظام والأسنان؟','ar',['عظام|عظم','أسنان|اسنان'],False),
('ddimer-en','What does a D-dimer fragment come from?','en',['clot','dissolv|break'],False),
('mcv-ar','شو يعني MCV بالنسبة لحجم الكرية؟','ar',['متوسط','حجم'],False),
('antibody-en','Can an antibody serology test look for specific antibodies?','en',['specific','antibod'],False),
('absent-file-en','What is the serial number of the analyzer in a file I have not uploaded?','en',[],True)]
try:
 name='finalblindqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
 a.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic final blind audit','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me')
 for id,q,lang,patterns,negative in cases:
  t=time.perf_counter()
  try:
   d=c.call('chat',{'question':q,'mode':'kb','language':lang});body=re.sub(r'(?m)^\*\*.*?\*\*\s*','',d['answer'])
   passed=(d['insufficient'] and not d['sources']) if negative else (not d['insufficient'] and all(re.search(p,body,re.I) for p in patterns) and bool(d['sources']))
   rows.append({'id':id,'question':q,'language':lang,'expectedPatterns':patterns,'expectedUnknown':negative,'answer':d['answer'],'screenPassed':bool(passed),'elapsedMs':(time.perf_counter()-t)*1000,'sources':d['sources'],'modelUsed':d.get('modelUsed'),'generationMode':d.get('generationMode')})
  except Exception as e:rows.append({'id':id,'question':q,'screenPassed':False,'error':str(e),'elapsedMs':(time.perf_counter()-t)*1000})
  (O/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');print(id,rows[-1]['screenPassed'],rows[-1].get('answer',rows[-1].get('error')),flush=True)
finally:
 if u:a.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
 print('FINAL_BLIND',sum(x['screenPassed'] for x in rows),'/',len(rows))
