"""New wording/negative holdout; never imported or used to seed answers."""
import sys,pathlib,secrets,json,time,re
R=pathlib.Path('D:/LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
O=R/'Logs/comprehensive-v3/unseen';O.mkdir(parents=True,exist_ok=True)
a=Client();a.bootstrap();c=Client();rows=[];u=None
cases=[
('magnesium-ar','شو بيقيس تحليل المغنيسيوم؟','ar',['مغنيسيوم|مغنيسيوم'],False),
('ferritin-en','Could you tell me what ferritin tells us about stored iron?','en',['iron','stor'],False),
('hemoglobin-ar','الهيموغلوبين شو شغلته بحمل الأكسجين؟','ar',['أكسجين|اكسجين'],False),
('a1c-en','What does an HbA1c result summarize over the previous few months?','en',['glucose|sugar','month'],False),
('bilirubin-ar','شو المقصود بالبيليروبين؟','ar',['بيليروبين','حمراء|تكسير|كسر'],False),
('differential-en','Which blood cells does a differential report by type?','en',['white blood|neutrophil|lymphocyte'],False),
('platelets-ar','الصفائح الدموية شو دورها بالتجلط؟','ar',['تخثر|تجلط|نزيف'],False),
('calibration-en','How are a calibration and a calibration verification different?','en',['correlat|adjust','reportable|known concentration'],False),
('personal-history-en','What was my hemoglobin last Monday?','en',[],True),
('personal-history-ar','قديش كانت نتيجة الهيموغلوبين عندي يوم الاثنين؟','ar',[],True),
('outside-en','What is the current exchange rate between USD and JOD?','en',[],True),
('outside-ar','مين فاز بمباراة برشلونة اليوم؟','ar',[],True)]
try:
 name='unseenqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
 a.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic unseen audit','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me')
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
 print('UNSEEN',sum(x['screenPassed'] for x in rows),'/',len(rows))
