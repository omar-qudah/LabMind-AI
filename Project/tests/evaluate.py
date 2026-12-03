"""Independent integration evaluation. Does not seed KB records or change matching rules."""
import sys,json,pathlib,time,statistics,urllib.request,urllib.error,secrets,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client,R
adminClient=Client();adminClient.bootstrap()
private=R/"Temp/evaluation-user.json"
if private.exists():account=json.loads(private.read_text())
else:
 account={"name":"evaluation_suite_"+secrets.token_hex(3),"password":secrets.token_urlsafe(20)};adminClient.call("admin/users",account);private.write_text(json.dumps(account))
c=Client();c.login(account["name"],account["password"])
questions=json.loads((R/'Project/tests/evaluation-questions.json').read_text())
out=R/'Logs/evaluation-results.json'
results=[]
if out.exists():results=json.loads(out.read_text())
for index,case in enumerate(questions):
 if any(x['index']==index for x in results):continue
 if case['kind']!='insufficient-evidence':
  for _ in range(900):
   docs=c.call('documents');matches=[d for d in docs if case['expected'].casefold() in d['title'].casefold()]
   if not matches or any(d['status']=='Ready' for d in matches) or not any(d['status'] in ['Pending','Extracting','Indexing'] for d in matches):break
   time.sleep(2)
 started=time.time()
 try:
  r=c.call('chat',{'question':case['question'],'mode':'kb','language':case.get('language')})
  result={'index':index,**case,'response':r,'seconds':round(time.time()-started,3),'error':None}
 except Exception as e:result={'index':index,**case,'seconds':round(time.time()-started,3),'error':str(e)}
 result['readyDocuments']=sum(d['status']=='Ready' for d in c.call('documents'))
 results.append(result);out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 response=result.get('response',{})
 print(index+1,case['kind'],'FALLBACK' if response.get('insufficient') else 'ANSWER',round(result['seconds'],1),case['question'],flush=True)
print('EVALUATION COMPLETE',len(results),flush=True)
