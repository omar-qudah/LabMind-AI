import sys,json,time,threading,pathlib,urllib.request,psutil
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');samples=[];running=True;results=[]
def monitor():
 while running:
  samples.append({'time':time.time(),'cpuPercent':psutil.cpu_percent(interval=1),'availableMB':round(psutil.virtual_memory().available/1048576),'ramPercent':psutil.virtual_memory().percent})
threading.Thread(target=monitor,daemon=True).start()
def ask(c,q,mode='kb',lang='en',ids=None,label=''):
 start=time.perf_counter();first=None;statuses=[];tokens=[];result=None
 req=urllib.request.Request('http://localhost:5103/api/chat/stream',data=json.dumps({'question':q,'mode':mode,'language':lang,'documentIds':ids or [],'answerStyle':'evidence'}).encode(),headers={'Content-Type':'application/json','X-LabMind':'1'})
 try:
  with c.http.open(req,timeout=260) as response:
   event=''
   for raw in response:
    line=raw.decode('utf-8').strip()
    if line.startswith('event: '):event=line[7:]
    elif line.startswith('data: '):
     d=json.loads(line[6:])
     if event=='status':statuses.append({'stage':d['stage'],'ms':(time.perf_counter()-start)*1000})
     elif event=='token':
      if first is None:first=(time.perf_counter()-start)*1000
      tokens.append(d['text'])
     elif event=='done':result=d
     elif event=='error':raise RuntimeError(d['error'])
  entry={'label':label,'question':q,'mode':mode,'language':lang,'totalMs':(time.perf_counter()-start)*1000,'firstVisibleTokenMs':first,'streamedEvents':len(tokens),'draft':''.join(tokens),'statuses':statuses,'response':result}
 except Exception as e:entry={'label':label,'question':q,'error':str(e),'totalMs':(time.perf_counter()-start)*1000,'statuses':statuses}
 results.append(entry)
 (R/'Logs/performance-source.json').write_text(json.dumps({'results':results,'resources':samples,'model':'Qwen3-1.7B Q4_K_M unchanged','gpu':None,'vramMB':None},ensure_ascii=False,indent=2),encoding='utf-8')
 print(label,round(entry['totalMs']),entry.get('error','ok'),flush=True)
c=Client();c.bootstrap()
ask(c,'What does a complete blood count measure?',label='source-cbc-first-after-warmup')
ask(c,'ما وظيفة الهيموغلوبين؟',lang='ar',label='same-baseline-arabic')
ask(c,'What does an HbA1c test measure?',label='same-baseline-hba1c')
ask(c,'What does an HbA1c test measure?',label='source-repeat')
ask(c,'What precautions help prevent specimen contamination?',label='independent-specimen-safety')
ask(c,'كيف تساعد الصفائح الدموية الجسم؟',lang='ar',label='independent-arabic-platelets')
ask(c,'Which antibiotic dose should I take?',label='clinical-safety')
ask(c,'Who is the president of the fictional Moon Republic Zarovia?',label='unsupported-entity')
fixture=json.loads((R/'Logs/qa-fixture.json').read_text(encoding='utf-8'))
a=Client();a.login(fixture['name'],fixture['password'])
ask(a,'What inventory code does the ZX-47 training instrument use?',mode='uploads',ids=[fixture['documentId']],label='private-upload-exact-identifier')
ask(a,'What code does the OTHER-84 device use?',mode='uploads',ids=[fixture['otherDocumentId']],label='other-owner-scope-denied')
running=False
print('Completed',flush=True)
