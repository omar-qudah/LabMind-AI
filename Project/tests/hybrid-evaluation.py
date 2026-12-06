import sys,time,json,pathlib,statistics
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
r=pathlib.Path(r'D:\LabMind');c=Client();c.bootstrap()
questions=[
('Which test counts red cells, white cells, and platelets?',1),
('What protein in red blood cells transports oxygen?',7),
('شو الفحص اللي بوضح متوسط السكر خلال شهرين أو ثلاثة؟',14),
('كيف يساعد فحص الكرياتينين بتقييم عمل الكلى؟',11),
('Which blood test assesses stored iron?',143),
('How is the time taken for blood to clot assessed using INR?',16),
('كيف بتساعد الصفائح الدموية بوقف النزيف؟',8),
('What does the thyroid stimulating hormone blood test measure?',239),
('What does a laboratory biosafety risk assessment consider?',260),
('Explain laboratory calibration verification.',28),
('How does FHIR support electronic healthcare information exchange?',19),
('شو يعني خطة ضبط جودة مخصصة للمختبر IQCP؟',246)]
rows=[]
for q,expected in questions:
 for mode in ['keyword','semantic','hybrid']:
  t=time.perf_counter();d=c.call('manage/retrieval-test',{'question':q,'mode':mode});hits=d['result']['hits'];row={'question':q,'expectedDocumentId':expected,'mode':mode,'elapsedMs':(time.perf_counter()-t)*1000,'stageTimings':d['result']['timings'],'documentIds':[h['documentId'] for h in hits],'recallAt1':any(h['documentId']==expected for h in hits[:1]),'recallAt3':any(h['documentId']==expected for h in hits[:3]),'recallAt12':any(h['documentId']==expected for h in hits[:12]),'scores':[{k:h[k] for k in ['vectorId','documentId','keywordRaw','keywordScore','semanticScore','normalizedSemantic','score']} for h in hits[:5]]}
  if mode=='hybrid':
   fusion={}
   for key in ['lexical','semantic']:
    for rank,h in enumerate(d['result'][key],1):
     v=h['vectorId'];fusion.setdefault(v,{'documentId':h['documentId'],'score':0});fusion[v]['score']+=.5/(60+rank)
   ranked=sorted(fusion.values(),key=lambda x:x['score'],reverse=True);row['rrfRecallAt1']=any(h['documentId']==expected for h in ranked[:1]);row['rrfRecallAt3']=any(h['documentId']==expected for h in ranked[:3])
  rows.append(row)
  (r/'Logs/hybrid-evaluation.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({m:{'tests':len([x for x in rows if x['mode']==m]),'recallAt1':sum(x['recallAt1'] for x in rows if x['mode']==m),'recallAt3':sum(x['recallAt3'] for x in rows if x['mode']==m),'recallAt12':sum(x['recallAt12'] for x in rows if x['mode']==m),'meanMs':statistics.mean(x['elapsedMs'] for x in rows if x['mode']==m)} for m in ['keyword','semantic','hybrid']},indent=2))
