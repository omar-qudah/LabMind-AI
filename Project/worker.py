import sys,socket,select
sys.path.insert(0,r"D:\LabMind\Project")
import os,json,pathlib,re,hashlib,time,traceback,io,csv,zipfile,gc,urllib.request
from http.server import HTTPServer,BaseHTTPRequestHandler
R=pathlib.Path(r'D:\LabMind')
os.environ['TOKENIZERS_PARALLELISM']='false';os.environ['OMP_NUM_THREADS']='2'
import numpy as np,onnxruntime as ort,psutil
from tokenizers import Tokenizer
from qdrant_client import QdrantClient,models
from bs4 import BeautifulSoup
CONFIG=json.loads((R/'private.settings.json').read_text(encoding='utf-8-sig'));TOKEN=CONFIG['WorkerToken']
sess=None;tok=None
embedding_cache={};corpus_cache={};revision=0;query_cache_scope=0
from hybrid_search import search as hybrid_search
def wait_for_llm_sleep():
 if not CONFIG.get('LowMemoryMode',False):return
 for _ in range(90):
  try:
   req=urllib.request.Request('http://127.0.0.1:5114/props',headers={'Authorization':'Bearer '+CONFIG['LlmToken']})
   with urllib.request.urlopen(req,timeout=3) as response:props=json.load(response)
   if props.get('is_sleeping'):return
  except Exception:pass
  time.sleep(.3)
 raise RuntimeError('Local LLM has not released its memory. Retry after the current request completes.')
def load_models(embedding=True):
 global sess,tok
 if embedding:
  wait_for_llm_sleep()
  if sess is None:
   opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1;opt.enable_cpu_mem_arena=False;opt.enable_mem_pattern=False
   sess=ort.InferenceSession(str(R/'Models/e5/onnx/model_quantized.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
 if tok is None:
  tok=Tokenizer.from_file(str(R/'Models/e5/tokenizer.json'));tok.enable_truncation(max_length=512);tok.enable_padding()
def release_models():
 if not CONFIG.get("LowMemoryMode",False):return
 global sess,tok
 sess=None;tok=None;gc.collect()
db=QdrantClient(path=str(R/'VectorDatabase'),force_disable_check_same_thread=True)
if not db.collection_exists('labmind'):db.create_collection('labmind',vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE))
def embed(texts,query=False):
 key=(query_cache_scope,tuple(texts)) if query else None
 if key is not None and key in embedding_cache:return embedding_cache[key]
 load_models(True)
 enc=tok.encode_batch([('query: ' if query else 'passage: ')+t for t in texts])
 ids=np.array([x.ids for x in enc],dtype=np.int64);mask=np.array([x.attention_mask for x in enc],dtype=np.int64)
 feed={'input_ids':ids,'attention_mask':mask}
 if 'token_type_ids' in [x.name for x in sess.get_inputs()]:feed['token_type_ids']=np.zeros_like(ids)
 out=sess.run(None,feed)[0]
 v=(out*mask[:,:,None]).sum(1)/np.maximum(mask.sum(1)[:,None],1) if out.ndim==3 else out
 result=(v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)).tolist()
 if key is not None:
  if len(embedding_cache)>128:embedding_cache.clear()
  embedding_cache[key]=result
 return result
def extract(path):
 load_models(False)
 p=pathlib.Path(path).resolve()
 if not any(p.is_relative_to((R/x).resolve()) for x in ['Documents','Uploads']):raise ValueError('Path outside document directories')
 if not p.is_file() or p.stat().st_size>30*1024*1024:raise ValueError('File missing or exceeds 30MB')
 ext=p.suffix.lower();raw=p.read_bytes();segments=[];pages=0
 if ext=='.pdf':
  if not raw.startswith(b'%PDF-'):raise ValueError('Invalid PDF signature')
  from pypdf import PdfReader
  reader=PdfReader(io.BytesIO(raw));pages=len(reader.pages)
  for n,page in enumerate(reader.pages,1):
   # Native text order preserves prose columns/paragraphs better than a rendered
   # whitespace grid, which previously merged unrelated columns into sentences.
   text=page.extract_text(extraction_mode='plain') or ''
   if text.strip():segments.append({'text':text,'page':n,'section':'Page '+str(n)})
  if not segments:raise ValueError('Scanned PDF: no text layer. OCR unavailable; use a searchable PDF.')
 elif ext in ['.docx','.xlsx']:
  if not raw.startswith(b'PK'):raise ValueError('Invalid Office signature')
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if sum(x.file_size for x in z.infolist())>100*1024*1024:raise ValueError('Expanded Office exceeds 100MB')
   if ('word/document.xml' if ext=='.docx' else 'xl/workbook.xml') not in z.namelist():raise ValueError('Office file type mismatch')
  if ext=='.docx':
   from docx import Document
   d=Document(io.BytesIO(raw));section='Document';text=[]
   for para in d.paragraphs:
    if para.style.name.startswith('Heading'):
     if text:segments.append({'text':'\n'.join(text),'page':None,'section':section});text=[]
     section=para.text
    text.append(para.text)
   if text:segments.append({'text':'\n'.join(text),'page':None,'section':section})
   for n,table in enumerate(d.tables,1):segments.append({'text':'\n'.join(' | '.join(c.text for c in row.cells) for row in table.rows),'page':None,'section':'Table '+str(n)})
  else:
   from openpyxl import load_workbook
   w=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
   for s in w:
    rows=[]
    for row in s.iter_rows(values_only=True):
     rows.append(' | '.join('' if x is None else str(x) for x in row))
     if len(rows)>50000:raise ValueError('Too many spreadsheet rows')
    segments.append({'text':'\n'.join(rows),'page':None,'section':s.title})
 elif ext in ['.txt','.md','.html','.htm','.csv']:
  if b'\x00' in raw[:2000]:raise ValueError('Binary content in text file')
  text=raw.decode('utf-8-sig')
  if ext in ['.html','.htm']:
   soup=BeautifulSoup(text,'html.parser')
   for el in soup.select('script,style,nav,footer,header,form,aside,.references,#references,.share,.social-share'):el.decompose()
   main=soup.select_one('#mplus-content') or soup.select_one('main') or soup.select_one('article') or soup.body or soup
   section='Document';buf=[]
   for el in main.find_all(['h1','h2','h3','p','li','table','dt','pre']):
    if el.name in ['p','li'] and el.find_parent(['li','table']):continue
    val=el.get_text(' ',strip=True)
    if el.name=='li' and val and not re.search(r'[.!?؟:]$',val):val+='.'
    if el.name.startswith('h'):
     if buf:segments.append({'text':'\n'.join(buf),'page':None,'section':section});buf=[]
     section=val
     if re.match(r'^(references|sources|related health topics)$',section,re.I):break
    elif el.name=='table':buf.append('\n'.join(' | '.join(c.get_text(' ',strip=True) for c in row.find_all(['th','td'])) for row in el.find_all('tr')))
    elif val:buf.append(val)
   if buf:segments.append({'text':'\n'.join(buf),'page':None,'section':section})
  elif ext=='.csv':segments=[{'text':'\n'.join(' | '.join(row) for row in csv.reader(io.StringIO(text))),'page':None,'section':'CSV table'}]
  else:segments=[{'text':text,'page':None,'section':p.stem}]
 else:raise ValueError('Unsupported extension')
 chunks=[]
 for s in segments:
  text=re.sub(r'[ \t]+',' ',s['text']).strip();text=re.sub(r'\n{3,}','\n\n',text)
  if len(text)<35:continue
  tok.no_truncation();enc=tok.encode(text,add_special_tokens=False);tok.enable_truncation(max_length=512)
  ids=enc.ids
  for start in range(0,len(ids),320):
   end=min(start+400,len(ids));a=enc.offsets[start][0];b=enc.offsets[end-1][1]
   # Move token-window edges to complete sentence/line boundaries where possible.
   if start>0:
    boundary=re.search(r'(?:[.!?؟]\s+|\n)',text[a:min(b,a+360)])
    if boundary:a+=boundary.end()
    else:
     while a<b and a>0 and text[a-1].isalnum() and text[a].isalnum():a+=1
   if end<len(ids):
    boundaries=list(re.finditer(r'[.!?؟](?=\s)|\n',text[a:b]))
    if boundaries and boundaries[-1].start()>max(80,(b-a)//2):b=a+boundaries[-1].end()
    else:
     while b>a and b<len(text) and text[b-1].isalnum() and text[b].isalnum():b-=1
   chunk=text[a:b].strip()
   if len(chunk)>35:chunks.append({'text':chunk,'page':s['page'],'section':s['section']})
   if end==len(ids):break
 text=' '.join(s['text'] for s in segments)
 if not chunks:raise ValueError('No meaningful extractable text')
 return {'chunks':chunks,'pages':pages,'language':'ar' if len(re.findall('[\u0600-\u06ff]',text))>len(text)*.15 else 'en','hash':hashlib.sha256(raw).hexdigest()}
def runtime_memory():
 totals={}
 for p in psutil.process_iter(['name','exe','cmdline','memory_info']):
  try:
   exe=p.info.get('exe') or '';cmd=' '.join(p.info.get('cmdline') or [])
   name=p.info.get('name') or ''
   if (exe.lower().startswith(str(R).lower()) and name.lower() in ['python.exe','llama-server.exe']) or (name.lower()=='dotnet.exe' and str(R/'Project/publish/LabMind.dll').lower() in cmd.lower()):
    totals[name]=totals.get(name,0)+round(p.info['memory_info'].rss/1048576)
  except (psutil.AccessDenied,psutil.NoSuchProcess):pass
 return totals
class Handler(BaseHTTPRequestHandler):
 def log_message(self,fmt,*args):print(time.strftime('%H:%M:%S'),fmt%args,flush=True)
 def reply(self,status,data):
  body=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  if self.headers.get('X-Worker-Key')!=TOKEN:return self.reply(401,{'error':'Unauthorized'})
  if self.path=='/health':return self.reply(200,{'ready':True,'embeddingLoaded':sess is not None,'translationPairs':list(sys.modules['local_translation'].MODELS) if 'local_translation' in sys.modules else [],'cpuPercent':psutil.cpu_percent(interval=None),'ramPercent':psutil.virtual_memory().percent,'embedding':'multilingual-e5-small INT8','dimensions':384,'vectorStore':'Qdrant persistent local mode','vectors':db.count('labmind').count,'ramMB':round(psutil.Process().memory_info().rss/1048576),'availableRamMB':round(psutil.virtual_memory().available/1048576),'diskD':psutil.disk_usage('D:\\')._asdict(),'diskC':psutil.disk_usage('C:\\')._asdict(),'ownedProcessRamMB':runtime_memory(),'gpu':'CPU only; no CUDA GPU'})
  return self.reply(404,{})
 def do_POST(self):
  global revision,query_cache_scope
  if self.headers.get('X-Worker-Key')!=TOKEN:return self.reply(401,{'error':'Unauthorized'})
  try:
   size=int(self.headers.get('Content-Length','0'))
   if size>16*1024*1024:raise ValueError('Payload too large')
   d=json.loads(self.rfile.read(size))
   if self.path=='/extract':result=extract(d['path'])
   elif self.path=='/upsert':
    points=d['points'];vectors=embed([p['text'] for p in points])
    db.upsert('labmind',points=[models.PointStruct(id=p['vectorId'],vector=v,payload={k:p[k] for k in ['documentId','ownerId','kb','categoryId','text']}) for p,v in zip(points,vectors)])
    result={'count':len(points)}
   elif self.path=='/delete':
    db.delete('labmind',models.FilterSelector(filter=models.Filter(must=[models.FieldCondition(key='documentId',match=models.MatchValue(value=d['documentId']))])));result={'deleted':True}
   elif self.path=='/metadata':
    db.set_payload('labmind',payload={'categoryId':int(d['categoryId'])},points=models.Filter(must=[models.FieldCondition(key='documentId',match=models.MatchValue(value=int(d['documentId'])))]));result={'updated':True}
   elif self.path=='/embed':result={'vectors':embed(d['texts'],d.get('query',False))}
   elif self.path=='/inventory':
    counts={};offset=None
    while True:
     points,offset=db.scroll('labmind',limit=256,offset=offset,with_vectors=False,with_payload=True)
     for p in points:counts[str(p.payload['documentId'])]=counts.get(str(p.payload['documentId']),0)+1
     if offset is None:break
    result={'counts':counts}
   elif self.path=='/translate':
    from local_translation import translate
    def disconnected():
     ready,_,_=select.select([self.connection],[],[],0)
     return bool(ready) and self.connection.recv(1,socket.MSG_PEEK)==b''
    result=translate(d['text'],d['target'],d['scope'],disconnected,source_title=d.get('sourceTitle',''))
   elif self.path=='/warmup':
    load_models(True);embed(['laboratory test'],True)
    if d.get('translation'):
     from local_translation import get
     get('en-ar').translate('Blood test.');get('ar-en').translate('فحص الدم.')
    result={'ready':True}
   elif self.path=='/hybrid':
    query_cache_scope=int(d.get('userId',0))
    use_cache=d.get('settings',{}).get('caching',True)
    if not use_cache:embedding_cache.clear()
    result=hybrid_search(db,models,embed,d,corpus_cache if use_cache else {},revision)
    if not use_cache:embedding_cache.clear()
   elif self.path=='/search':
    uid=int(d['userId']);mode=d['mode']
    own=models.Filter(must=[models.FieldCondition(key='ownerId',match=models.MatchValue(value=uid)),models.FieldCondition(key='kb',match=models.MatchValue(value=False))])
    kb=models.FieldCondition(key='kb',match=models.MatchValue(value=True))
    allowed=kb if mode=='kb' else own if mode=='uploads' else models.Filter(should=[kb,own]) if mode=='all' else None
    if allowed is None:raise ValueError('Invalid mode')
    must=[allowed];ids=d.get('documentIds',[])
    if ids:must.append(models.FieldCondition(key='documentId',match=models.MatchAny(any=ids)))
    if d.get('categoryId'):must.append(models.FieldCondition(key='categoryId',match=models.MatchValue(value=d['categoryId'])))
    hits=db.query_points('labmind',query=embed([d['question']],True)[0],query_filter=models.Filter(must=must),limit=24).points
    terms=set(re.findall(r'\w+',d['question'].lower()))-{'what','the','is','of','how','does','a','are','in'}
    results=[]
    for h in hits:
     words=set(re.findall(r'\w+',h.payload['text'].lower()));lexical=len(terms&words)/max(len(terms),1)
     heading=' '.join(h.payload['text'].splitlines()[:2]).lower();question=d['question'].lower()
     is_result=bool(re.search(r'result|\bhigh\b|\blow\b|interpret|reference|normal range|abnormal|positive|negative|نتيج|نتائج|مرتفع|منخفض|ارتفاع|انخفاض|مرجعي',question))
     is_how=bool(re.search(r'how to|prepare|collection|instructions|كيف|تحضير|تجهيز',question))
     is_why=bool(re.search(r'why|used for|purpose|benefit|ليش|لماذا|فائدة|هدف|استخدام',question))
     is_function=bool(re.search(r'function|role|what do.*do|what do.*help|وظيف|كيف.*تساعد|شو.*بيعمل',question))
     is_definition=bool(re.search(r'what is|what are|define|ما هو|ما هي|ما المقصود|شو يعني',question))
     bonus=0.0
     if re.search(r'results mean|do the results|interpretation',heading):
      bonus+=.04 if is_result else -.075
     if re.search(r'what is |what are |definition|introduction',heading) and (is_definition or is_function):bonus+=.04
     if re.search(r'used for|why do i|purpose',heading) and is_why:bonus+=.04
     if re.search(r'prepare|happens during|collection|procedure',heading) and is_how:bonus+=.04
     results.append({'vectorId':h.id,'documentId':h.payload['documentId'],'semanticScore':h.score,'score':h.score*.88+lexical*.12+bonus})
    result={'hits':sorted(results,key=lambda x:x['score'],reverse=True)[:12]}
   else:return self.reply(404,{})
   if self.path in ['/upsert','/delete','/metadata']:revision+=1;corpus_cache.clear()
   release_models();self.reply(200,result)
  except Exception as e:release_models();traceback.print_exc();self.reply(400,{'error':str(e)})
print('LabMind worker ready at 127.0.0.1:5113',flush=True)
try:HTTPServer(('127.0.0.1',5113),Handler).serve_forever()
finally:db.close()
