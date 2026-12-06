import sys,pathlib,json,secrets,urllib.request,time
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');c=Client();c.bootstrap();checks=[];id=None
def check(name,value):
 checks.append({'name':name,'passed':bool(value)})
 (R/'Logs/kb-lifecycle.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
boundary='LabMind'+secrets.token_hex(12);parts=[]
def field(name,value):parts.append('--'+boundary+'\r\nContent-Disposition: form-data; name="'+name+'"\r\n\r\n'+value+'\r\n')
field('knowledgeBase','true');field('sourceUrl','https://example.invalid/labmind-synthetic-qa');field('license','Original synthetic QA text; no clinical use')
parts.append('--'+boundary+'\r\nContent-Disposition: form-data; name="files"; filename="qa-shared-lifecycle.txt"\r\nContent-Type: text/plain\r\n\r\nSynthetic nonclinical training fixture. Device DEMO-72 has inventory tag CHECK-593. This is not a manufacturer manual.\r\n--'+boundary+'--\r\n')
try:
 req=urllib.request.Request('http://localhost:5103/api/documents/upload',data=''.join(parts).encode(),headers={'X-LabMind':'1','Content-Type':'multipart/form-data; boundary='+boundary})
 with c.http.open(req,timeout=120) as response:id=json.load(response)[0]['id']
 c.wait_doc(id);d=next(x for x in c.call('manage/documents') if x['id']==id);check('shared upload indexed with actual vectors',d['vectors']>0 and d['chunks']==d['vectors'])
 c.call('manage/documents/'+str(id)+'/active',{'enabled':False},'PUT');d=next(x for x in c.call('manage/documents') if x['id']==id);check('deactivation removes vectors',not d['active'] and d['vectors']==0)
 check('inactive shared document hidden from regular retrieval scope',not any(x['id']==id for x in c.call('documents')))
 c.call('manage/documents/'+str(id)+'/active',{'enabled':True},'PUT');c.wait_doc(id);d=next(x for x in c.call('manage/documents') if x['id']==id);check('reactivation rebuilds vectors',d['active'] and d['vectors']==d['chunks'] and d['vectors']>0)
 c.call('documents/'+str(id)+'/metadata',{'title':'qa-shared-lifecycle-renamed.txt','categoryId':d['categoryId'],'organization':'Synthetic QA','sourceUrl':'https://example.invalid/labmind-qa-updated','license':'Original synthetic QA text'},'PATCH');c.wait_doc(id)
 d=next(x for x in c.call('manage/documents') if x['id']==id);check('metadata updates and reindex remain synchronized',d['organization']=='Synthetic QA' and d['title']=='qa-shared-lifecycle-renamed.txt' and d['vectors']==d['chunks'])
finally:
 if id:c.call('documents/'+str(id),method='DELETE')
check('shared deletion hidden from library',not any(x['id']==id for x in c.call('manage/documents')))
print(json.dumps(checks,indent=2))
