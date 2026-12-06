import sys,pathlib,json,time,urllib.request,threading
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');f=json.loads((R/'Logs/qa-fixture.json').read_text());c=Client();c.login(f['name'],f['password']);fast=Client();fast.login(f['name'],f['password'])
before=max([x['id'] for x in c.call('sessions')] or [0]);generating=threading.Event();rows=[];out={};started=time.perf_counter()
q='what inventory code does the ZX-47 training instrument use?'
def generate():
 try:
  req=urllib.request.Request('http://localhost:5103/api/chat/stream',data=json.dumps({'question':q,'mode':'uploads','documentIds':[f['documentId']],'answerStyle':'generated','language':'en'}).encode(),headers={'Content-Type':'application/json','X-LabMind':'1'})
  with c.http.open(req,timeout=180) as response:
   event=''
   for raw in response:
    line=raw.decode('utf-8').strip()
    if line.startswith('event: '):event=line[7:]
    elif line.startswith('data: '):
     d=json.loads(line[6:]);rows.append({'event':event,'ms':(time.perf_counter()-started)*1000})
     if event=='status' and d.get('stage')=='generating':generating.set()
     if event=='token':out['actualDraftToken']=d['text'];out['firstVisibleTokenMs']=(time.perf_counter()-started)*1000;out['cancelledAfterRealToken']=True;break
     if event=='error':out['error']=d['error'];break
     if event=='done':out['completedBeforeCancellation']=True;break
 except Exception as e:out['error']=str(e)
thread=threading.Thread(target=generate);thread.start()
if generating.wait(90):
 t=time.perf_counter();a=fast.call('chat',{'question':'What does a complete blood count measure?','mode':'kb','answerStyle':'evidence'});out['concurrentSourceMs']=(time.perf_counter()-t)*1000;out['concurrentSourceHasCitations']=bool(a['sources'])
thread.join(180)
time.sleep(2)
after=[s for s in c.call('sessions') if s['id']>before and s['title']==q[:65]]
out['cancelledDraftNotSaved']=bool(after) and all(len(c.call('sessions/'+str(s['id'])))==0 for s in after)
t=time.perf_counter();fast.call('chat',{'question':'Who rules the fictional Moon Republic Zarovia?','mode':'kb','answerStyle':'generated'});out['gateReleasedCheckMs']=(time.perf_counter()-t)*1000
out['events']=rows
(R/'Logs/streaming-cancellation.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
