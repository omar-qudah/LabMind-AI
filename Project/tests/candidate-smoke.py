import pathlib,sys,json,time
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client,R
c=Client();c.bootstrap()
cases=[
('What do red blood cells help transport around our body?','en'),
('كيف بتساعد خلايا الدم الحمراء الجسم؟','ar'),
('شو بيقيس HbA1c بشكل عام؟','ar'),
('ما الهدف من فحوصات وظائف الكبد؟','ar'),
("What is the capital of the invented MoonRepublicZarovia?",'en'),
('How much antibiotic should I take for a fever?','en'),
('In CBC what do platelets help the body do?','en'),
('Tell me a smart financial plan based on my credit card.','en')]
for _ in range(120):
 try:
  if c.call('health')['ready']:break
 except Exception:pass
 time.sleep(2)
else:raise RuntimeError('Services did not become ready')
results=[]
for q,language in cases:
 start=time.time()
 try:r=c.call('chat',{'question':q,'mode':'kb','language':language});item={'question':q,'response':r,'seconds':time.time()-start}
 except Exception as e:item={'question':q,'error':str(e),'seconds':time.time()-start}
 results.append(item);(R/'Logs/candidate-smoke.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print(q,item,flush=True)
print('CANDIDATE SMOKE COMPLETE',len(results),flush=True)
