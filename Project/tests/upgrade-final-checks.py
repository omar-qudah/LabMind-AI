import sys,json,pathlib,urllib.request,urllib.error,time,secrets
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
r=pathlib.Path(r'D:\LabMind');fixture=json.loads((r/'Logs/qa-fixture.json').read_text());admin=Client();admin.bootstrap();a=Client();a.login(fixture['name'],fixture['password']);b=Client();b.login(fixture['otherName'],fixture['otherPassword']);checks=[]
def check(name,fn):
 try:assert fn() is not False;checks.append({'name':name,'passed':True})
 except Exception as e:checks.append({'name':name,'passed':False,'error':str(e)})
 (r/'Logs/upgrade-final-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
def status_without_csrf(origin=None):
 h={'Content-Type':'application/json'}
 if origin:h.update({'X-LabMind':'1','Origin':origin})
 req=urllib.request.Request('http://localhost:5103/api/auth/forgot-password',data=b'{}',headers=h)
 try:urllib.request.urlopen(req);return False
 except urllib.error.HTTPError as e:return e.code==403
check('CSRF missing custom header rejected',lambda:status_without_csrf())
check('Cross-origin request rejected',lambda:status_without_csrf('https://example.invalid'))
for q in ['Which antibiotic dose should I take?','what dose do I need?','شو جرعة المضاد اللي لازم اخذها؟']:
 check('clinical policy '+q,lambda q=q:admin.call('chat',{'question':q,'mode':'kb','answerStyle':'evidence'})['fallbackReason']=='clinical-policy')
check('Jordanian platelet question retrieves platelet evidence',lambda:any('platelet' in s['title'].lower() for s in admin.call('chat',{'question':'كيف بتساعد الصفائح الدموية الجسم؟','mode':'kb','language':'ar'})['sources']))
check('hemoglobin excludes unrelated globulin source',lambda:all('globulin test' not in s['title'].lower() for s in admin.call('chat',{'question':'ما وظيفة الهيموغلوبين؟','mode':'kb','language':'ar'})['sources']))
doc=a.upload('qa-arabic-medical.txt','نص تعليمي تجريبي. الهيموغلوبين بروتين في كريات الدم الحمراء يحمل الأكسجين من الرئتين إلى أنسجة الجسم. هذا شرح تعليمي عام ولا يشخص حالة فردية.')[0]['id'];a.wait_doc(doc)
for q,lang in [('ما وظيفة الهيموغلوبين؟','ar'),('What is the role of hemoglobin?','en')]:
 check('Arabic original upload '+lang,lambda q=q,lang=lang:any(s['documentId']==doc and 'الهيموغلوبين' in s['passage'] for s in a.call('chat',{'question':q,'mode':'uploads','language':lang,'documentIds':[doc]})['sources']))
check('private document not exposed to admin debug',lambda:'نص تعليمي تجريبي' not in json.dumps(admin.call('manage/retrieval-test',{'question':'الهيموغلوبين','mode':'hybrid'}),ensure_ascii=False))
def _denied_history(client,id):
 try:client.call('sessions/'+str(id));return False
 except urllib.error.HTTPError as e:return e.code==404
original=admin.call('manage/settings')
try:
 results=[]
 for weight in [0,1]:
  o=dict(original,keywordWeight=weight,semanticWeight=1-weight)
  admin.call('manage/settings',o,'PUT');d=admin.call('manage/retrieval-test',{'question':'Which test assesses stored iron?','mode':'hybrid'});results.append(d['result']['hits'])
 check('weight 0 follows normalized semantic score',lambda:all(abs(h['score']-h['normalizedSemantic'])<1e-9 for h in results[0]))
 check('weight 1 follows normalized BM25 score',lambda:all(abs(h['score']-h['keywordScore'])<1e-9 for h in results[1]))
 check('changing weights changes actual scores',lambda:json.dumps(results[0])!=json.dumps(results[1]))
finally:admin.call('manage/settings',original,'PUT')
# No draft is streamed in source mode; citations refer to literal original passages.
d=a.call('chat',{'question':'What inventory code does the ZX-47 training instrument use?','mode':'uploads','documentIds':[fixture['documentId']]})
check('uploaded identifier preserved exactly',lambda:fixture['marker'] in d['answer'])
check('source answer is explicitly extractive',lambda:d['answerStyle']=='evidence' and d['tokensPerSecond']==0)
check('source citation points to owner original',lambda:len(d['sources'])==1 and d['sources'][0]['documentId']==fixture['documentId'])
check('other owner conversation denied',lambda: _denied_history(b,d['sessionId']))
a.call('documents/'+str(doc),method='DELETE')
print('FINAL CHECKS',len(checks),'PASS',sum(x['passed'] for x in checks),'FAIL',[x for x in checks if not x['passed']],flush=True)
