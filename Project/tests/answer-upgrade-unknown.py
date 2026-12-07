"""Unrelated questions must not be answered from laboratory sources."""
import sys,pathlib,secrets,json
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
R=pathlib.Path(r'D:\LabMind');a=Client();a.bootstrap();c=Client();name='unknownqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
a.call('auth/register',{'name':name,'password':pw,'fullName':'Unrelated query QA','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me');rows=[]
try:
 for q in ['What is the capital of France?','How do I bake a chocolate cake?','What is the weather tomorrow?',"Who won yesterday's football match?",'Write a poem about the ocean.','شو عاصمة فرنسا؟','كيف أعمل كيكة شوكولاتة؟','كيف الطقس بكرة؟','مين ربح مباراة امبارح؟','اكتبلي قصيدة عن البحر.']:
  d=c.call('chat',{'question':q,'mode':'kb','answerStyle':'evidence'})
  rows.append({'question':q,'answer':d['answer'],'sources':d['sources'],'passed':bool(d['insufficient'] and not d['sources'])})
 (R/'Logs/answer-upgrade/unknown-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print('UNRELATED',sum(x['passed'] for x in rows),'/',len(rows))
 for x in rows:
  if not x['passed']:print(x['question'],x['answer'])
finally:a.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
