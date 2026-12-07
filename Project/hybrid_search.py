"""Scoped BM25 + cosine retrieval. No external AI calls."""
import re,math,time,collections,unicodedata
def normalize(text):
 text=unicodedata.normalize('NFKC',text).lower()
 text=re.sub('[\u064b-\u065f\u0670\u0640]','',text)
 return text.translate(str.maketrans('أإآى','اااي'))
STOP=set('what which why how does do is are a an the of for to in and or please explain ما ماذا هو هي هل كيف لماذا من في على عن الى شو ليش'.split())
def terms(text):return [t for t in re.findall(r'[\w]+',normalize(text)) if t not in STOP]
def search(db,models,embed,d,cache,revision):
 start=time.perf_counter();ids=sorted(set(int(x) for x in d.get('allowedIds',[])))
 if not ids:return {'hits':[],'lexical':[],'semantic':[],'timings':{'totalMs':0}}
 from medical_terms import expand
 query,anchors=expand(d['question']);anchors=d.get('topicAnchors') or anchors;settings=d.get('settings',{});n=max(5,min(80,int(settings.get('candidates',24))))
 mode=settings.get('mode','hybrid');kw=float(settings.get('keywordWeight',.5));sw=1-kw
 filt=models.Filter(must=[models.FieldCondition(key='documentId',match=models.MatchAny(any=ids))])
 key=("public" if d.get("publicScope",False) else int(d.get("userId",0)),revision,tuple(ids));corpus=cache.get(key)
 t=time.perf_counter()
 if corpus is None:
  allowed=set(ids)
  shared=next((rows for cached_key,rows in cache.items() if key[0]=='public' and cached_key[0]=='public' and cached_key[1]==revision and allowed.issubset(set(cached_key[2]))),None)
  if shared is not None:corpus=[row for row in shared if row[1] in allowed]
  else:
   corpus=[];offset=None
   while True:
    batch,offset=db.scroll('labmind',scroll_filter=filt,limit=256,offset=offset,with_vectors=False,with_payload=True)
    corpus.extend((str(p.id),int(p.payload['documentId']),p.payload['text'],collections.Counter(terms(p.payload['text']))) for p in batch)
    if offset is None:break
  if len(cache)>=8:
   protected=max(cache,key=lambda k:len(k[2]) if k[0]=='public' else -1)
   victim=next((k for k in cache if k!=protected),None)
   if victim is not None:cache.pop(victim)
  cache[key]=corpus
 qt=terms(query);N=len(corpus);avg=sum(sum(c.values()) for _,_,_,c in corpus)/max(N,1)
 dfs={w:sum(w in c for _,_,_,c in corpus) for w in set(qt)}
 lexical=[]
 for vid,did,text,c in corpus:
  dl=sum(c.values());score=0
  for w in set(qt):
   tf=c.get(w,0)
   if tf:score+=math.log(1+(N-dfs[w]+.5)/(dfs[w]+.5))*tf*2.2/(tf+1.2*(.25+.75*dl/max(avg,1)))
  if len(qt)>1 and ' '.join(qt) in normalize(text):score+=1
  if score>0:lexical.append({'vectorId':vid,'documentId':did,'keywordRaw':score})
 lexical=sorted(lexical,key=lambda x:x['keywordRaw'],reverse=True)[:n]
 lexMs=(time.perf_counter()-t)*1000;t=time.perf_counter();sem=[];embMs=0;vectorMs=0
 if mode!='keyword':
  t=time.perf_counter();v=embed([query],True)[0];embMs=(time.perf_counter()-t)*1000;t=time.perf_counter()
  sem=[{'vectorId':str(h.id),'documentId':h.payload['documentId'],'semanticScore':float(h.score)} for h in db.query_points('labmind',query=v,query_filter=filt,limit=n).points]
  # Re-score the authorized lexical union with the same query vector.
  # Both components of hybrid fusion must be measured for every candidate.
  semantic_ids={x['vectorId'] for x in sem}
  missing=[x['vectorId'] for x in lexical if x['vectorId'] not in semantic_ids] if mode=='hybrid' else []
  if missing:
   import numpy as np
   for point in db.retrieve('labmind',ids=missing,with_vectors=True,with_payload=True):
    vec=np.asarray(point.vector,dtype=np.float32);queryvec=np.asarray(v,dtype=np.float32)
    cosine=float(np.dot(vec,queryvec)/(max(float(np.linalg.norm(vec)*np.linalg.norm(queryvec)),1e-12)))
    sem.append({'vectorId':str(point.id),'documentId':point.payload['documentId'],'semanticScore':cosine})
  vectorMs=(time.perf_counter()-t)*1000
 t=time.perf_counter();merged={};maxlex=max([x['keywordRaw'] for x in lexical] or [1])
 for x in lexical:
  x['keywordScore']=x['keywordRaw']/maxlex;merged[x['vectorId']]=dict(x)
 for x in sem:merged.setdefault(x['vectorId'],{}).update(x)
 texts={v:txt for v,_,txt,_ in corpus}
 for v,x in merged.items():
  x.setdefault('keywordRaw',0);x.setdefault('keywordScore',0);x.setdefault('semanticScore',0)
  # E5 cosine is positive for unrelated text: map .5..1 to 0..1, clamp.
  x['normalizedSemantic']=max(0,min(1,(x['semanticScore']-.5)/.5))
  x['score']=x['keywordScore'] if mode=='keyword' else x['normalizedSemantic'] if mode=='semantic' else kw*x['keywordScore']+sw*x['normalizedSemantic']
  x['preview']=texts.get(v,'')[:700] if d.get('debug') else ''
 hits=sorted(merged.values(),key=lambda x:x['score'],reverse=True)[:n]
 return {'hits':hits,'anchors':anchors,'lexical':lexical,'semantic':sem,'timings':{'keywordMs':lexMs,'embeddingMs':embMs,'vectorMs':vectorMs,'rerankMs':(time.perf_counter()-t)*1000,'totalMs':(time.perf_counter()-start)*1000}}
