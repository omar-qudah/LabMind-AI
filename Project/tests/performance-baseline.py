import sys,time,json,pathlib,threading,urllib.request
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
import psutil
r=pathlib.Path(r'D:\LabMind')
samples=[];running=True
def monitor():
 while running:
  samples.append({'time':time.time(),'cpuPercent':psutil.cpu_percent(interval=1),'availableMB':round(psutil.virtual_memory().available/1048576),'usedMB':round(psutil.virtual_memory().used/1048576)})
threading.Thread(target=monitor,daemon=True).start()
c=Client();c.bootstrap();results=[]
for q,lang in [('What does a complete blood count measure?','en'),('ما وظيفة الهيموغلوبين؟','ar'),('What does an HbA1c test measure?','en')]:
 t=time.perf_counter()
 try:
  a=c.call('chat',{'question':q,'mode':'kb','language':lang});results.append({'question':q,'language':lang,'totalMs':(time.perf_counter()-t)*1000,'response':a})
 except Exception as e:results.append({'question':q,'error':str(e),'totalMs':(time.perf_counter()-t)*1000})
 (r/'Logs/performance-baseline.json').write_text(json.dumps({'results':results,'resources':samples,'gpu':'No supported compute GPU; VRAM unavailable'},ensure_ascii=False,indent=2),encoding='utf-8')
running=False
print('Baseline complete',flush=True)
