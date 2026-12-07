"""Ensure one uploaded passage can answer about two different subjects without swapping them."""
import pathlib,sys,secrets,json,re
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
R=pathlib.Path(r'D:\LabMind');a=Client();a.bootstrap();c=Client();name='subjectqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1';did=None
a.call('auth/register',{'name':name,'password':pw,'fullName':'File subject QA','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me');rows=[]
try:
 did=c.upload('two-subjects.txt','Synthetic laboratory teaching text. A microscope magnifies small objects. Hemoglobin transports oxygen in red blood cells. This document does not contain patient results or treatment instructions.')[0]['id'];c.wait_doc(did)
 for q,lang,pattern in [
 ('What does the microscope do?','en','magnif'),
 ("Explain the microscope's function.",'en','magnif'),
 ('What does hemoglobin do?','en','oxygen'),
 ('Describe the role of hemoglobin in this document.','en','oxygen'),
 ('شو بيعمل المجهر حسب الملف؟','ar','تكب|يكب|صغير|بكب'),
 ('شو وظيفة الهيموغلوبين حسب الملف؟','ar','أكسجين|اكسجين')]:
  d=c.call('chat',{'question':q,'mode':'uploads','documentIds':[did],'language':lang,'answerStyle':'evidence'})
  rows.append({'question':q,'answer':d['answer'],'passed':bool(not d['insufficient'] and re.search(pattern,d['answer'],re.I) and any(s['documentId']==did for s in d['sources'])),'sources':d['sources']})
finally:
 if did:c.call('documents/'+str(did),method='DELETE')
 a.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
 (R/'Logs/answer-upgrade/file-subjects.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print('FILE SUBJECTS',sum(x['passed'] for x in rows),'/',len(rows))
 for x in rows:print(x['question'],x['answer'])
