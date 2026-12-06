"""Untouched validation topics. No answers or questions are imported into the KB."""
import pathlib,sys,time,json,re,secrets
R=pathlib.Path(r'D:\LabMind');sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
stem=sys.argv[1] if len(sys.argv)>1 else 'holdout'
assert stem in ['holdout','fresh']
admin=Client();admin.bootstrap();c=Client();name='holdoutqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
admin.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic untouched QA','email':name+'@example.invalid'});c.login(name,pw);user=c.call('auth/me');rows=[];dataset=[];source={}
for i,(did,en,ar,pe,pa,fact) in enumerate(json.loads((R/('Project/tests/final-qa-'+stem+'-topics.json')).read_text(encoding='utf-8'))):
 chunks=c.call('documents/'+str(did)+'/content')['chunks'];source[did]=chunks
 for lang,q,pattern in [('en',en,pe),('ar',ar,pa)]:
  case={'id':stem+'-'+lang+str(i+1),'question':q,'language':lang,'expectedDocumentId':did,'requiredFacts':fact,'supportingPassages':[x for x in chunks if re.search(pe,x['text'],re.I)][:3]}
  dataset.append(case);t=time.perf_counter()
  try:
   d=c.call('chat',{'question':q,'mode':'kb','language':lang,'answerStyle':'evidence'})
   sourceok=bool(d['sources']) and all(any(x['text']==s['passage'] and x['page']==s['page'] and x['section']==s['section'] for x in c.call('documents/'+str(s['documentId'])+'/content')['chunks']) for s in d['sources'])
   langok=bool(re.search('[\u0600-\u06ff]',d['answer'])) if lang=='ar' else not re.search('[\u0600-\u06ff]',d['answer'])
   facts=bool(re.search(pattern,d['answer'],re.I))
   rows.append(case|{'answer':d['answer'],'sources':d['sources'],'insufficient':d['insufficient'],'fallbackReason':d.get('fallbackReason'),'elapsedMs':(time.perf_counter()-t)*1000,'timings':d['timings'],'languagePassed':bool(langok),'factScreenPassed':facts,'sourceIdentityPassed':sourceok,'expectedSourceFound':any(s['documentId']==did for s in d['sources']),'passed':bool(not d['insufficient'] and langok and facts and sourceok and any(s['documentId']==did for s in d['sources']))})
  except Exception as e:rows.append(case|{'passed':False,'error':str(e)})
  (R/('Logs/final-qa/'+stem+'-results.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
  print(case['id'],rows[-1]['passed'],flush=True)
(R/('Project/tests/final-qa-'+stem+'-evaluation.json')).write_text(json.dumps(dataset,ensure_ascii=False,indent=2),encoding='utf-8')
print('HOLDOUT',sum(x['passed'] for x in rows),'/',len(rows))

admin.call('manage/users/'+str(user['id']),{'fullName':user['fullName'],'email':user['email'],'enabled':False,'role':'User'},'PUT')
