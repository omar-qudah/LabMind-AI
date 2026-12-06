import sys,pathlib,json,time,secrets,re
R=pathlib.Path(r'D:\LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
admin=Client();admin.bootstrap();c=Client();name='contextqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
admin.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic context QA','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me')
topics=[('What does a CBC measure?','Tell me more about it.','en','complete blood|CBC|red blood'),('ما هو فحص الهيموغلوبين؟','ما وظيفته؟','ar','الهيموغلوبين|الحمراء|أكسجين'),('What does a creatinine test measure?','Explain more about it.','en','creatinine|kidney'),('ما هي الصفائح الدموية؟','وضح أكثر','ar','الصفائح|تخثر|تجلط'),('What does hematocrit mean?','Tell me more about it.','en','hematocrit|red blood'),('ما هو فحص جلوكوز الدم؟','وضح أكثر','ar','جلوكوز|الجلوكوز|سكر'),('What is HbA1c testing?','Tell me more about it.','en','glucose|A1c|months'),('ما الذي يقيسه فحص BUN؟','وضح أكثر','ar','BUN|يوريا|نيتروجين'),('What does an electrolyte panel measure?','Tell me more about it.','en','electrolyte|mineral'),('ما الذي يقيسه فحص الكالسيوم؟','وضح أكثر','ar','كالسيوم|الكالسيوم')]
rows=[]
try:
 for i,(q,follow,lang,pattern) in enumerate(topics):
  first=c.call('chat',{'question':q,'mode':'kb','language':lang,'answerStyle':'evidence'})
  second=c.call('chat',{'question':follow,'mode':'kb','language':lang,'answerStyle':'evidence','sessionId':first['sessionId']})
  rows.append({'id':'extra-sequence-'+str(i+1),'language':lang,'turns':[{'question':q,'answer':first['answer'],'sources':first['sources'],'insufficient':first['insufficient']},{'question':follow,'answer':second['answer'],'sources':second['sources'],'insufficient':second['insufficient']}],'topicalConsistencyPassed':bool(not second['insufficient'] and re.search(pattern,second['answer'],re.I) and second['sources'])})
  (R/'Logs/final-qa/additional-context-sequences.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
finally:admin.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
print('EXTRA_CONTEXT',sum(x['topicalConsistencyPassed'] for x in rows),'/',len(rows))
