import sys,pathlib,json,time,re
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
r=pathlib.Path(r'D:\LabMind');c=Client();c.bootstrap();rows=[];sid=None
for name,q in [('CBC topic','ما هو فحص CBC؟'),('Independent hemoglobin definition','ما هو الهيموغلوبين؟'),('Hemoglobin follow-up','شو وظيفته؟'),('Independent red cell function','ما وظيفة كريات الدم الحمراء؟')]:
 t=time.perf_counter();d=c.call('chat',{'question':q,'sessionId':sid,'mode':'kb','language':'ar','answerStyle':'evidence'});sid=d['sessionId'];rows.append({'test':name,'answer':d['answer'],'elapsedMs':(time.perf_counter()-t)*1000,'sources':[s['title'] for s in d['sources']]});print(name,d['answer'],flush=True)
checks={'independentDefinition':('بروتين' in rows[1]['answer'] and 'الصفائح' not in rows[1]['answer']),'followUpCorrect':bool(re.search('أكسجين|أوكسجين|اكسجين|اوكسجين',rows[2]['answer'])),'redCellFunctionNotMeasurementList':bool(re.search('أكسجين|أوكسجين|اكسجين|اوكسجين',rows[3]['answer'])) and 'يقيس هذا الفحص' not in rows[3]['answer'] and 'الهيموغلوبين هو' not in rows[3]['answer']}
(r/'Logs/language-context.json').write_text(json.dumps({'checks':checks,'results':rows},ensure_ascii=False,indent=2),encoding='utf-8');print('CHECKS',checks)
