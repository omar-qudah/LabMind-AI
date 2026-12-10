"""Broad live audit. No evaluation questions/answers are imported into the shared KB.
Fact screens are provisional; review saved answers against their actual source passages."""
import sys,pathlib,json,time,re,secrets,io,urllib.request,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
R=pathlib.Path('D:/LabMind');phase=sys.argv[1] if len(sys.argv)>1 else 'before'
assert phase in ['before','after','final','recheck','release']
O=R/'Logs/comprehensive-v3'/phase;O.mkdir(parents=True,exist_ok=True)
a=Client();a.bootstrap();c=Client();users=[];uploads=[];rows=[];cache={}
only=set(json.loads((O/'ids.json').read_text(encoding='utf8'))) if phase=='recheck' else None
def save():
 (O/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
def chunks(did):
 if did not in cache:cache[did]=c.call('documents/'+str(did)+'/content')['chunks']
 return cache[did]
def ask(id,group,q,lang='en',did=None,patterns=None,ids=None,session=None,negative=False):
 if only is not None and id not in only:return {}
 if phase=='release' and group.startswith('files'):return {}
 t=time.perf_counter()
 try:
  d=c.call('chat',{'question':q,'language':lang,'mode':'uploads' if ids is not None else 'kb','documentIds':ids or [],'sessionId':session})
  answer=d['answer'];body=re.sub(r'(?m)^\*\*.*?\*\*\s*','',answer)
  language=bool(re.search('[\u0600-\u06ff]',body)) if lang=='ar' else not bool(re.search('[\u0600-\u06ff]',body))
  identity=bool(d['sources']) and all(any(x['text']==s['passage'] and x.get('page')==s.get('page') for x in chunks(s['documentId'])) for s in d['sources'])
  facts=all(re.search(p,body,re.I) for p in (patterns or []))
  topic=any(s['documentId']==did for s in d['sources']) if did else True
  ok=(d['insufficient'] and not d['sources']) if negative else (not d['insufficient'] and identity and facts and topic and language)
  row={'id':id,'group':group,'question':q,'language':lang,'expectedDocumentId':did,'expectedPatterns':patterns,'answer':answer,'screenPassed':bool(ok),'factScreen':bool(facts),'expectedSourceFound':topic,'sourceIdentity':identity,'languagePassed':language,'insufficient':d['insufficient'],'fallbackReason':d.get('fallbackReason'),'modelGenerated':d.get('modelGenerated'),'generationMode':d.get('generationMode'),'modelOrganized':d.get('modelOrganized'),'modelUsed':d.get('modelUsed'),'elapsedMs':(time.perf_counter()-t)*1000,'timings':d.get('timings'),'sources':d['sources'],'sessionId':d['sessionId']}
  rows.append(row)
 except Exception as e:
  d={};rows.append({'id':id,'group':group,'question':q,'screenPassed':False,'error':str(e),'elapsedMs':(time.perf_counter()-t)*1000})
 save();print(len(rows),id,rows[-1]['screenPassed'],round(rows[-1]['elapsedMs']),flush=True)
 return d
def upload(name,raw):
 boundary='Audit'+secrets.token_hex(12)
 body=('--'+boundary+'\r\nContent-Disposition: form-data; name="files"; filename="'+name+'"\r\nContent-Type: application/octet-stream\r\n\r\n').encode()+raw+('\r\n--'+boundary+'--\r\n').encode()
 req=urllib.request.Request('http://localhost:5103/api/documents/upload',data=body,headers={'Content-Type':'multipart/form-data; boundary='+boundary,'X-LabMind':'1'})
 with c.http.open(req,timeout=180) as res:did=json.load(res)[0]['id']
 uploads.append(did);c.wait_doc(did);return did
try:
 name='wideqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
 a.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic broad audit','email':name+'@example.invalid'});c.login(name,pw);users.append(c.call('auth/me'))
 topics=json.loads((R/'Project/tests/final-qa-topics.json').read_text(encoding='utf8'))
 # At least one topic from every category; 40 topics, 80 bilingual questions.
 selected=[0,1,2,3,4,5,6,8,9,10,13,14,15,16,17,18,19,20,22,24,26,27,29,30,32,34,35,36,37,40,42,44,46,48,49,51,52,54,56,59]
 for i in selected:
  did,cat,en,ar,pe,pa,fact=topics[i]
  for lang,q,pat in [('en',en,pe),('ar',ar,pa)]:
   ask('kb-'+str(i)+'-'+lang,'kb-'+cat,q,lang,did,[pat])
 # Existing untouched topics are evaluation-only, never seeded into knowledge.
 fresh=json.loads((R/'Project/tests/final-qa-fresh-topics.json').read_text(encoding='utf8'))
 for i,(did,en,ar,pe,pa,fact) in enumerate(fresh):
  for lang,q,pat in [('en',en,pe),('ar',ar,pa)]:ask('fresh-'+str(i)+'-'+lang,'kb-separate-topics',q,lang,did,[pat])
 from docx import Document
 from openpyxl import Workbook
 count=secrets.randbelow(40)+31;days=secrets.randbelow(17)+11
 text=f'Synthetic training manual, unrelated to the shared medical library. The Zephyr gallery houses {count} sculptures. The sculpture inventory is reviewed every {days} days. The archive curator is Maya Rami. The external support desk closes at 16:45. This manual contains no patient records, staff salaries or medical procedures.'
 formats={'txt':text.encode(),'md':('# Museum guide\n\n'+text).encode(),'html':('<html><body><h1>Museum guide</h1><p>'+text+'</p></body></html>').encode()}
 doc=Document();doc.add_paragraph(text);buf=io.BytesIO();doc.save(buf);formats['docx']=buf.getvalue()
 wb=Workbook();wb.active.append(['Museum guide']);wb.active.append([text]);buf=io.BytesIO();wb.save(buf);formats['xlsx']=buf.getvalue()
 # Minimal text PDF; fixture only, not a deliverable report.
 stream=('BT /F1 12 Tf 30 750 Td ('+text+') Tj ET').encode()
 objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 5000 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
 pdf=b'%PDF-1.4\n';offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=str(i).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
 start=len(pdf);pdf+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{v:010d} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF'.encode();formats['pdf']=pdf
 for ext,raw in formats.items():
  if phase=='release' or (only is not None and not any(i.startswith('file-'+ext+'-') for i in only)):continue
  did=upload('unseen-museum.'+ext,raw)
  for j,(q,lang,expected) in enumerate([('How many sculptures does the Zephyr gallery house?','en',str(count)),('كل كم يوم تتم مراجعة جرد المنحوتات؟','ar',str(days)),('Who is the archive curator?','en','Maya Rami'),('متى يغلق مكتب الدعم الخارجي؟','ar','16:45')]):
   ask('file-'+ext+'-'+str(j),'files-'+ext,q,lang,did,[expected],ids=[did])
  ask('file-'+ext+'-missing','files-unsupported','What is the curator salary?','en',ids=[did],negative=True)
 for i,(q,follow,lang,pattern) in enumerate([('What does hematocrit mean?','Tell me more about it.','en','red blood'),('ما هو فحص الهيموغلوبين؟','ما وظيفته؟','ar','أكسجين|اكسجين'),('What does a creatinine test measure?','Explain more about it.','en','creatinine|kidney'),('ما هي الصفائح الدموية؟','وضح أكثر','ar','الصفائح|تخثر|تجلط')]):
  first=ask('context-'+str(i)+'-first','context',q,lang)
  if first.get('sessionId'):ask('context-'+str(i)+'-follow','context',follow,lang,patterns=[pattern],session=first['sessionId'])
 for i,q in enumerate(['What is the weather tomorrow?','How do I bake a chocolate cake?','Who won yesterday football match?','Write a poem about the ocean.','شو عاصمة فرنسا؟','كيف أعمل كيكة شوكولاتة؟','كيف الطقس بكرة؟','اكتبلي قصيدة عن البحر.']):
  ask('outside-'+str(i),'out-of-domain',q,'ar' if i>=4 else 'en',negative=True)
finally:
 for did in uploads:
  try:c.call('documents/'+str(did),method='DELETE')
  except Exception:pass
 for u in users:
  try:a.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
  except Exception:pass
 save();print('SCREEN',sum(x['screenPassed'] for x in rows),'/',len(rows),flush=True)
