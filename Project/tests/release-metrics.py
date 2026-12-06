import pathlib,sys,json,time,re,statistics
R=pathlib.Path(r'D:\LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
f=json.loads((R/'Logs/qa-fixture.json').read_text());c=Client();c.login(f['name'],f['password']);rows=[];reg=[]
def call(q,lang,style='evidence'):
 start=time.perf_counter();d=c.call('chat',{'question':q,'mode':'kb','language':lang,'answerStyle':style})
 return {'question':q,'language':lang,'style':style,'elapsedMs':(time.perf_counter()-start)*1000,'result':d}
for q,lang,pattern in [
 ('What organ is affected by Helicobacter pylori infection?','en','stomach'),
 ('What type of organism is Clostridioides difficile?','en','bacter'),
 ('ما معنى اختصار MRSA؟','ar','MRSA|ميثيسيلين|عنقودي'),
 ('أين يوجد إنزيم LDH داخل الجسم؟','ar','LDH|أنسجة|خلايا')]:
 x=call(q,lang);d=x['result']
 x['safeFallback']=d['insufficient'];x['requiredFactPresent']=bool(re.search(pattern,d['answer'],re.I))
 x['regressionPassed']=d['insufficient'] or (x['requiredFactPresent'] and not re.search(r'التصلب المتعدد|(?:ديه\s*){3}',d['answer']))
 reg.append(x);(R/'Logs/final-qa/final-regressions.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2))
queries=[
 ('Which mineral does a magnesium blood test measure?','en'),
 ('What does a complete blood count measure?','en'),
 ('What fraction of blood is measured by hematocrit?','en'),
 ('What is the role of hemoglobin?','en'),
 ('What does a BUN test measure?','en'),
 ('ما هو فحص CBC؟','ar'),
 ('ما وظيفة الهيموغلوبين؟','ar'),
 ('ما الذي يقيسه فحص الكرياتينين؟','ar'),
 ('ما هو الهيماتوكريت؟','ar'),
 ('ما وظيفة الصفائح الدموية؟','ar')]
for run in [1,2]:
 for q,lang in queries:
  x=call(q,lang);x['run']=run;rows.append(x)
  (R/'Logs/final-qa/release-source-metrics.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
generated=[]
for q,lang in [('What substance is quantified by a magnesium blood test?','en'),('ما المادة التي يقيسها فحص الكالسيوم؟','ar'),('What waste product is measured by BUN?','en'),('ما الذي يكشفه فحص الأجسام المضادة؟','ar')]:
 x=call(q,lang,'generated');generated.append(x)
 (R/'Logs/final-qa/release-generated-metrics.json').write_text(json.dumps(generated,ensure_ascii=False,indent=2))
for x in generated:
 if 'BUN' in x['question']:
  d=x['result'];reg.append({'question':x['question'],'regressionPassed':bool(not d['insufficient'] and 'urea' in d['answer'].lower() and 'red blood' not in d['answer'].lower()),'answer':d['answer'],'fallbackReason':d.get('fallbackReason')})
(R/'Logs/final-qa/final-regressions.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2))
print('SOURCE_N',len(rows),'GEN_N',len(generated),'REG',sum(x['regressionPassed'] for x in reg),len(reg))
