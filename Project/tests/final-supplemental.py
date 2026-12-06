import sys,pathlib,json,urllib.request,urllib.error,secrets
R=pathlib.Path(r'D:\LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
f=json.loads((R/'Logs/qa-fixture.json').read_text());c=Client();c.login(f['name'],f['password']);rows=[];ids=[]
def check(name,ok,details=None):rows.append({'test':name,'passed':bool(ok),'details':details})
def upload(name,raw):
 b='QA'+secrets.token_hex(12);body=('--'+b+'\r\nContent-Disposition: form-data; name="files"; filename="'+name+'"\r\nContent-Type: application/octet-stream\r\n\r\n').encode()+raw+('\r\n--'+b+'--\r\n').encode()
 req=urllib.request.Request('http://localhost:5103/api/documents/upload',data=body,headers={'X-LabMind':'1','Content-Type':'multipart/form-data; boundary='+b})
 with c.http.open(req,timeout=120) as res:return json.load(res)
try:
 for name,raw in [('malware.exe',b'NOT_EXECUTABLE'),('bad.pdf',b'not a PDF file'),('binary.txt',b'hello\0' * 10),('bad.docx',b'PKinvalidoffice')]:
  try:upload(name,raw);check('reject '+name,False)
  except urllib.error.HTTPError as e:check('reject '+name,e.code==400)
 did=upload('final-alias.htm',b'<html><body><h1>Training alias</h1><p>The SUNRISE-914 teaching rack holds 31 empty tubes. This is a fictional non-clinical example.</p></body></html>')[0]['id'];ids.append(did);c.wait_doc(did)
 cont=c.call('documents/'+str(did)+'/content')
 check('HTM extraction and indexing',any('SUNRISE-914' in x['text'] for x in cont['chunks']))
 c.call('documents/'+str(did)+'/reindex',{});check('reindex ready',c.wait_doc(did)['status']=='Ready')
 d=c.call('chat',{'question':'How many tubes does the SUNRISE-914 teaching rack hold?','mode':'uploads','documentIds':[did],'answerStyle':'evidence'})
 check('HTM answer numeric/source','31' in d['answer'] and any(s['documentId']==did for s in d['sources']),d)
 longtext='\n'.join('Training record ITEM-'+str(i)+' contains a fictional observation for chunk boundary verification.' for i in range(1,141))
 did=c.upload('Final-long-chunks.txt',longtext)[0]['id'];ids.append(did);c.wait_doc(did)
 chunkset=c.call('documents/'+str(did)+'/content')['chunks'];combined=' '.join(x['text'] for x in chunkset)
 check('long document chunking retains all identifiers',all('ITEM-'+str(i) in combined for i in range(1,141)) and len(chunkset)>2,{'chunks':len(chunkset)})
 check('English chunks avoid split-word starts',all(not __import__('re').match('^[a-z]',x['text']) for x in chunkset))
 for days in [26,29]:
  did=c.upload('Conflicting-training-'+str(days)+'.txt','Synthetic training protocol ALPHA-623.\nReview interval: '+str(days)+' days\nThese fictional records are for a software exercise, not clinical use.')[0]['id'];ids.append(did);c.wait_doc(did)
 d=c.call('chat',{'question':'What review interval is recorded for the ALPHA-623 training protocol?','mode':'uploads','documentIds':ids[-2:],'answerStyle':'evidence','language':'en'})
 check('conflicting structured values disclosed','different values' in d['answer'] and len(d['sources'])==2,d)
 d=c.call('chat',{'question':'ما فترة المراجعة في بروتوكول ALPHA-623؟','mode':'uploads','documentIds':ids[-2:],'answerStyle':'evidence','language':'ar'})
 check('conflicting values Arabic clarification','قيم' in d['answer'] and len(d['sources'])==2,d)
finally:
 for did in ids:
  try:c.call('documents/'+str(did),method='DELETE')
  except Exception:pass
 (R/'Logs/final-supplemental.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print('SUPPLEMENTAL',sum(x['passed'] for x in rows),'/',len(rows),[x['test'] for x in rows if not x['passed']])
