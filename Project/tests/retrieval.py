"""Measure actual candidate retrieval separately from answer generation.
Expected source-title fragments are a diagnostic proxy, not exhaustive clinical relevance labels."""
import pathlib,sys,json,time,urllib.request,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client,R
c=Client();c.bootstrap();docs={d['id']:d for d in c.call('documents') if d['isKnowledgeBase'] and d['status']=='Ready'}
cfg=json.loads((R/'private.settings.json').read_text());questions=json.loads((R/'Project/tests/evaluation-questions.json').read_text());results=[]
for index,case in enumerate(questions):
 if case['kind']=='insufficient-evidence':continue
 relevant=[id for id,d in docs.items() if case['expected'].casefold() in d['title'].casefold()]
 req=urllib.request.Request('http://127.0.0.1:5113/search',data=json.dumps({'question':case['question'],'userId':1,'mode':'kb','documentIds':[]}).encode(),headers={'Content-Type':'application/json','X-Worker-Key':cfg['WorkerToken']})
 started=time.time();hits=json.load(urllib.request.urlopen(req,timeout=120))['hits']
 found=[int(h['documentId']) for h in hits]
 result={'index':index,'question':case['question'],'expected':case['expected'],'relevantDocuments':relevant,'candidateDocumentIds':found,'candidateTitles':[docs[id]['title'] for id in found if id in docs],'recallAt1':bool(relevant and set(relevant)&set(found[:1])),'recallAt3':bool(relevant and set(relevant)&set(found[:3])),'recallAt12':bool(relevant and set(relevant)&set(found[:12])),'seconds':time.time()-started,'hits':hits}
 results.append(result)
 (R/'Logs/retrieval-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print('RETRIEVAL COMPLETE',len(results),'labels available',sum(bool(r['relevantDocuments']) for r in results),flush=True)
