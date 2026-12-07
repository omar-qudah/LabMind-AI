"""Independent source-field and ownership tests. Values are generated at execution, never KB seeds."""
import sys,pathlib,secrets,json,time,re,urllib.error
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');out=R/'Logs/answer-upgrade';admin=Client();admin.bootstrap();c=Client();other=Client();rows=[];users=[];docs=[]
pw=secrets.token_urlsafe(20)+'Aa1';nonce=secrets.token_hex(4)
def ask(label,q,lang,did,pattern,mode='uploads',ids=True):
 t=time.perf_counter()
 try:
  d=c.call('chat',{'question':q,'language':lang,'mode':mode,'documentIds':[did] if ids else [],'answerStyle':'evidence'})
  body=re.sub(r'^\*\*.*?\*\*\s*','',d['answer'])
  ok=not d['insufficient'] and re.search(pattern,body,re.I) and any(s['documentId'] in ([did] if ids else docs) for s in d['sources'])
  rows.append({'id':label,'question':q,'answer':d['answer'],'passed':bool(ok),'elapsedMs':(time.perf_counter()-t)*1000,'sources':d['sources']})
 except Exception as e:rows.append({'id':label,'question':q,'passed':False,'error':str(e)})
 (out/'file-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print(label,rows[-1]['passed'],flush=True)
try:
 for x,suffix in [(c,'a'),(other,'b')]:
  name='fileqa_'+nonce+suffix;admin.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic file QA','email':name+'@example.invalid'});x.login(name,pw);users.append(x.call('auth/me'))
 n=secrets.randbelow(50)+20;days=secrets.randbelow(40)+14;code='IX-'+str(secrets.randbelow(8000)+1000)
 en=f'Synthetic teaching inventory. The ORBIT-731 cabinet contains {n} sealed training vials. Review takes place every {days} days. Inventory code: {code}. Project coordinator: Hala Nasser. Storage location: room 305. Review date: 2027-03-16. Never heat the training vials. These are fictional demonstration values.'
 ar=f'وثيقة تدريب مصطنعة. عدد القوارير التعليمية في صندوق ORBIT-731 هو {n}. فترة المراجعة كل {days} يوما. رمز المخزون: {code}. منسق المشروع: هالة ناصر. موقع التخزين: غرفة 305. تاريخ المراجعة: 2027-03-16. ممنوع تسخين القوارير التعليمية.'
 for name,text in [('random-inventory.txt',en),('random-inventory-ar.txt',ar)]:
  did=c.upload(name,text)[0]['id'];docs.append(did);c.wait_doc(did)
  questions=[
   ('How many training vials are in ORBIT-731?','en',str(n)),
   ('What is the vial count for ORBIT-731?','en',str(n)),
   ('How many days separate ORBIT-731 reviews?','en',str(days)),
   ('What is the inventory code?','en',code),
   ('Who is the project coordinator?','en','Hala Nasser|هالة ناصر'),
   ('Where are the training vials stored?','en','305'),
   ('When is the review date?','en','2027-03-16'),
   ('What must not be done to the training vials?','en',r'Never|\bNo\b|not|ممنوع|لا'),
   ('كم عدد القوارير في ORBIT-731؟','ar',str(n)),
   ('كل كم يوم تتم المراجعة؟','ar',str(days)),
   ('ما رمز المخزون؟','ar',code),
   ('مين المسؤول عن المشروع؟','ar','Hala Nasser|هالة ناصر'),
   ('وين موقع التخزين؟','ar','305'),
   ('شو تاريخ المراجعة؟','ar','2027-03-16'),
   ('شو الممنوع بالنسبة للقوارير؟','ar','ممنوع|لا'),
   ('Summarize this document.','en',str(n)),
   ('لخص الملف بالعربي','ar',str(n)),
  ]
  for i,(q,lang,pat) in enumerate(questions):ask(name+str(i),q,lang,did,pat,'all' if i%2 else 'uploads')
 # Unique private topic can be searched without a preselected document.
 for lang,q in [('en','What is the vial count for ORBIT-731?'),('ar','كم عدد القوارير في ORBIT-731؟')]:ask('unselected-'+lang,q,lang,docs[0],str(n),ids=False)
 for did in docs:
  try:other.call('documents/'+str(did)+'/content');ok=False
  except urllib.error.HTTPError as e:ok=e.code in [401,403,404]
  rows.append({'id':'isolation-'+str(did),'passed':ok})
  d=other.call('chat',{'question':'Summarize this document','mode':'uploads','documentIds':[did]})
  rows.append({'id':'overview-isolation-'+str(did),'passed':d['insufficient'] and not d['sources']})
finally:
 for did in docs:
  try:c.call('documents/'+str(did),method='DELETE')
  except Exception:pass
 for u in users:
  try:admin.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
  except Exception:pass
 (out/'file-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print('FILES',sum(x['passed'] for x in rows),len(rows))
