"""Security, isolation, persistence, ingestion, deletion and conversation integration tests."""
import pathlib,sys,json,time,secrets,urllib.request,urllib.error,io,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client,R
results=[];admin=Client();admin.bootstrap();users=[]
for _ in range(90):
 if admin.call('health')['ready']:break
 time.sleep(2)
else:raise RuntimeError('Services not ready')
def record(name,ok,detail=''):
 results.append({'name':name,'passed':bool(ok),'detail':detail})
 (R/'Logs/integration-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 print(name,'PASS' if ok else 'FAIL',str(detail)[:140],flush=True)
def code(client,path,data=None,method=None):
 try:client.call(path,data,method);return 200
 except urllib.error.HTTPError as e:return e.code
for label in ['a','b']:
 name='evaluation_'+label+'_'+secrets.token_hex(3);password=secrets.token_urlsafe(18)
 u=admin.call('admin/users',{'name':name,'password':password,'role':'User'});c=Client();c.login(name,password);users.append((c,u))
a,au=users[0];b,bu=users[1]
record('non-admin cannot view admin metrics',code(a,'admin/metrics')==403)
record('non-admin cannot create users',code(a,'admin/users',{'name':'blocked','password':'notused-password-999'})==403)
text='Independent upload evaluation fixture. The Indigo archive review cycle lasts exactly 17 days. The verification marker is CORAL-742. Archive coordinator: fictional training unit. This document contains synthetic demonstration information and no patient data.'
doc=a.upload('indigo-training.txt',text)[0]['id'];a.wait_doc(doc)
record('new upload indexed',True,str(doc))
dup=a.upload('indigo-training.txt',text)[0];record('repeated upload idempotent',dup['duplicate'] and dup['id']==doc)
record('private upload hidden from other document list',not any(x['id']==doc for x in b.call('documents')))
record('private preview forbidden',code(b,'documents/'+str(doc)+'/content')==404)
record('private deletion forbidden',code(b,'documents/'+str(doc),method='DELETE')==404)
record('private reindex forbidden',code(b,'documents/'+str(doc)+'/reindex',{})==404)
try:a.upload('payload.exe','not executable');record('executable upload rejected',False)
except urllib.error.HTTPError as e:record('executable upload rejected',e.code==400)
try:a.upload('fake.pdf','This is not a PDF');record('false PDF signature rejected',False)
except urllib.error.HTTPError as e:record('false PDF signature rejected',e.code==400)
prompt='How many days does the Indigo archive review cycle last?'
responses={}
for mode in ['uploads','kb','all']:
 r=a.call('chat',{'question':prompt,'mode':mode,'documentIds':[]})
 responses[mode]=r
 ok=(r['insufficient'] if mode=='kb' else '17' in r['answer'] and any(s['documentId']==doc for s in r['sources']))
 record('knowledge mode '+mode,ok,{'answer':r['answer'],'sources':[s['title'] for s in r['sources']]})
sid=responses['uploads']['sessionId']
r=b.call('chat',{'question':prompt,'mode':'uploads','documentIds':[doc]})
record('retrieval excludes another users selected document',r['insufficient'] and not r['sources'],r['answer'])
record('conversation history isolated',code(b,'sessions/'+str(sid))==404)
record('conversation rename isolated',code(b,'sessions/'+str(sid),{'title':'blocked'},'PATCH')==404)
record('conversation deletion isolated',code(b,'sessions/'+str(sid),method='DELETE')==404)
r=a.call('chat',{'sessionId':sid,'question':'What about its verification marker?','mode':'uploads'})
record('follow-up retains source context','CORAL-742' in r['answer'] and not r['insufficient'],r['answer'])
r=a.call('chat',{'question':prompt,'mode':'uploads','categoryId':1})
record('category retrieval filter enforced',r['insufficient'] and not r['sources'])
a.call('sessions/'+str(sid),{'title':'Upload verification'},'PATCH')
record('conversation rename saved',any(s['id']==sid and s['title']=='Upload verification' for s in a.call('sessions')))
a.call('documents/'+str(doc)+'/reindex',{});a.wait_doc(doc);record('reindex succeeds',True)
a.call('documents/'+str(doc),method='DELETE')
record('deleted document hidden',not any(d['id']==doc for d in a.call('documents')))
r=a.call('chat',{'question':prompt,'mode':'uploads','documentIds':[doc]})
record('deleted document cannot be retrieved',r['insufficient'] and not r['sources'],r['answer'])
a.call('sessions/'+str(sid),method='DELETE');record('conversation deletion succeeds',code(a,'sessions/'+str(sid))==404)
# CSRF and worker authentication are checked without revealing tokens.
req=urllib.request.Request('http://localhost:5103/api/auth/logout',data=b'{}',headers={'Content-Type':'application/json'})
try:urllib.request.urlopen(req);record('CSRF header required',False)
except urllib.error.HTTPError as e:record('CSRF header required',e.code==403)
try:urllib.request.urlopen('http://127.0.0.1:5113/health');record('worker requires private key',False)
except urllib.error.HTTPError as e:record('worker requires private key',e.code==401)
for c,u in users:admin.call('admin/users/'+str(u['id']),{'enabled':False,'role':'User'},'PATCH')
record('disabled session rejected',code(a,'auth/me')==401)
print('INTEGRATION COMPLETE',sum(r['passed'] for r in results),'/',len(results),flush=True)
