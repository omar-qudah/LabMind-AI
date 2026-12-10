"""Local Marian translation with ONNX KV caching. No runtime network calls."""
import pathlib,json,re,time,hashlib,sqlite3
import numpy as np,onnxruntime as ort,sentencepiece as spm
from clinical_language import TERMS as CLINICAL_TERMS, controlled
R=pathlib.Path(r'D:\LabMind')
RULE_REVISION=hashlib.sha256((''.join(p.read_text(encoding='utf-8') for p in [pathlib.Path(__file__),R/'Project/clinical_language.py',R/'Project/topic-ontology.json'])).encode()).hexdigest()[:16]
TOPIC_LABELS={x['title']:x['arabicLabel'] for x in json.loads((R/'Project/topic-ontology.json').read_text(encoding='utf-8'))}
MODELS={};CACHE=sqlite3.connect(str(R/'Cache/translation-cache.sqlite'))
CACHE.execute('CREATE TABLE IF NOT EXISTS translations (cache_key TEXT PRIMARY KEY, text TEXT NOT NULL, created INTEGER NOT NULL)')
VERSIONS={'en-ar':'034a684356c19021a187cda4d7f823298b913921','ar-en':'09c7556866400dcc53562ba8d7035119e7d9a2c1'}
MEDICAL_AR={
 'red blood cells':'كريات الدم الحمراء','white blood cells':'كريات الدم البيضاء','blood cells':'خلايا الدم','platelet function':'وظيفة الصفائح الدموية','platelet count':'عدد الصفائح الدموية','platelets':'الصفائح الدموية','thrombocytes':'الصفيحات الدموية','bone marrow':'نخاع العظم','blood clotting':'تخثر الدم','blood clot':'خثرة دموية','hemoglobin a1c':'الهيموغلوبين السكري (HbA1c)','hba1c':'HbA1c','a1c':'A1c','hemoglobin':'الهيموغلوبين','hematocrit':'الهيماتوكريت','complete blood count':'تعداد الدم الكامل','blood glucose':'جلوكوز الدم','blood sugar':'سكر الدم','glucose':'الجلوكوز','insulin':'الإنسولين','diabetes':'السكري','creatinine':'الكرياتينين','ferritin':'الفيريتين','cholesterol':'الكوليسترول','triglycerides':'الدهون الثلاثية','bilirubin':'البيليروبين','albumin':'الألبومين','potassium':'البوتاسيوم','sodium':'الصوديوم','calcium':'الكالسيوم','thyroid':'الغدة الدرقية','oxygen':'الأكسجين','carbon dioxide':'ثاني أكسيد الكربون','antibodies':'الأجسام المضادة','antigens':'المستضدات','fasting':'الصيام','reference range':'المجال المرجعي','negative result':'نتيجة سلبية','positive result':'نتيجة إيجابية','quality control':'ضبط الجودة','quality assurance':'ضمان الجودة','calibration':'المعايرة'
}
MEDICAL_AR.update({'neutrophils': 'العدلات', 'lymphocytes': 'الخلايا اللمفاوية', 'monocytes': 'الخلايا الوحيدة', 'eosinophils': 'الحمضات', 'basophils': 'الخلايا القاعدية', 'reticulocytes': 'الخلايا الشبكية', 'immature': 'غير ناضجة', 'inflammation': 'الالتهاب', 'swelling': 'التورم', 'magnesium': 'المغنيسيوم', 'chloride': 'الكلوريد', 'electrolytes': 'الكهارل', 'electrolyte panel': 'لوحة الكهارل', 'anion gap': 'الفجوة الأنيونية', 'amylase': 'الأميلاز', 'lipase': 'الليباز', 'carbohydrates': 'الكربوهيدرات', 'immunoglobulins': 'الغلوبولينات المناعية', 'complement': 'المتممة', 'antinuclear antibodies': 'الأجسام المضادة للنواة', 'cortisol': 'الكورتيزول', 'thyroxine': 'الثيروكسين', 'triiodothyronine': 'ثلاثي يودوثيرونين', 'adrenocorticotropic hormone': 'الهرمون الموجه لقشر الكظر', 'thyroid-stimulating hormone': 'الهرمون المنبه للغدة الدرقية', 'pituitary gland': 'الغدة النخامية', 'adrenal glands': 'الغدد الكظرية', 'ketones': 'الكيتونات', 'nitrites': 'النيتريت', 'urobilinogen': 'اليوروبيلينوجين', 'urea nitrogen': 'نيتروجين اليوريا', 'urea': 'اليوريا', 'alanine aminotransferase': 'ناقلة أمين الألانين', 'aspartate aminotransferase': 'ناقلة أمين الأسبارتات', 'blood smear': 'لطاخة الدم', 'blood differential': 'العد التفريقي للدم', 'nasal swab': 'المسحة الأنفية', 'coagulation factors': 'عوامل التخثر', 'clotting factors': 'عوامل التخثر', 'coagulation': 'التخثر', 'D-dimer': 'دي دايمر', 'bacteria': 'البكتيريا', 'bacterial': 'بكتيري', 'fungi': 'الفطريات', 'fungal': 'فطري', 'parasites': 'الطفيليات', 'antibiotic': 'مضاد حيوي', 'antibiotics': 'المضادات الحيوية', 'antibiotic sensitivity': 'حساسية المضادات الحيوية', 'susceptibility': 'الحساسية للمضادات', 'nucleic acid': 'الحمض النووي', 'protein': 'بروتين', 'proteins': 'بروتينات', 'FDA': 'إدارة الغذاء والدواء الأمريكية'})

MEDICAL_AR.update({'urine':'البول','saliva':'اللعاب','sputum':'البلغم','stool':'البراز','pus':'القيح','mucus':'المخاط','tissue':'نسيج','tissues':'أنسجة'})

# Common grammatical nouns do not need placeholder protection; excessive placeholders reduced reliable decoding.
MEDICAL_AR.update(CLINICAL_TERMS)
MEDICAL_AR.update({'fast':'الصيام','risk assessment':'تقييم المخاطر','quality control plan':'خطة ضبط الجودة','quality assessment':'تقييم الجودة','calibration verification':'التحقق من المعايرة'})
for _term in ['protein','proteins','tissue','tissues']:
 MEDICAL_AR.pop(_term,None)

MEDICAL_AR={k.lower():v for k,v in MEDICAL_AR.items()}

def protected_sentence(model,text,target,cancel,extra=None):
 if target!='ar':return model.translate(text,cancel)
 safe=controlled(text,{**MEDICAL_AR,**(extra or {})})
 if safe:return safe
 text=re.sub(r'\b(urine|saliva|stool)\s*\((?:pee|spit|poop)\)',r'\1',text,flags=re.I)
 text=re.sub(r'([^.!?]+?) is ([^.!?]+?) that (your [a-z]+) (makes|produces|releases) ([^.!?]+)',lambda m:m[1]+' is '+m[2]+'. '+m[3]+' '+m[4]+' '+m[1]+' '+m[5],text,flags=re.I)
 replacements={};indefinite=set();counter=[0];original=text
 def allocate(value):
  existing=next((marker for marker,term in replacements.items() if term==value),None)
  if existing:return existing
  while 'ZX-'+str(9001+counter[0]) in original:counter[0]+=1
  marker='ZX-'+str(9001+counter[0]);counter[0]+=1;replacements[marker]=value;return marker
 unit_pattern=r'(?<![\w.])[-+]?\d+(?:\.\d+)?\s*(?:mmol/L|mg/dL|g/dL|mmHg|mIU/L|IU/L|mL|mg|kg|cm|mm|mEq/L|°C|°F|C|F|%)(?![A-Za-z])'

 local_terms={**(extra or {}),**MEDICAL_AR}
 pattern=r'(?<![A-Za-z])(?:(?P<term>'+'|'.join(re.escape(x) for x in sorted(local_terms,key=len,reverse=True))+r')|(?P<abbr>(?-i:[A-Z][A-Z0-9]{1,7}(?:-[A-Z0-9]{1,6})?s?)))(?![A-Za-z])'
 matches=list(re.finditer(pattern,text,flags=re.I));chunks=[];position=0;i=0
 while i<len(matches):
  m=matches[i];start,end=m.span();term=local_terms[m.group('term').lower()] if m.group('term') else m.group('abbr')
  if i+1<len(matches):
   following=matches[i+1];between=text[end:following.start()]
   if re.fullmatch(r'\s*(?:\(|,\s*also (?:called|known as)\s*)',between,re.I):
    other=local_terms[following.group('term').lower()] if following.group('term') else following.group('abbr')
    if other.lower() not in term.lower():term+=' ('+other+')'
    end=following.end()
    if between.strip()=='(' and text[end:end+1]==')':end+=1
    i+=1
  marker=allocate(term)
  if re.search(r'\b(?:a|an)\s+$',text[:start],re.I):indefinite.add(marker)
  chunks.append(text[position:start]);chunks.append(marker);position=end;i+=1
 chunks.append(text[position:]);masked=''.join(chunks);result=model.translate(masked,cancel)
 result=result.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
 if replacements:
  first=re.search(r'ZX-\d+',masked).group(0)
  for marker in replacements:
   if marker!=first and result.lstrip().startswith(marker) and result.count(marker)>1:result=result.lstrip()[len(marker):].lstrip()

 for marker,term in replacements.items():
  flexible=re.escape(marker).replace(r'\-',r'\s*-\s*')
  if marker in indefinite:result=re.sub(r'\ba\s+(?='+flexible+')','',result)
  if not re.search(flexible,result,re.I):raise ValueError('Translation lost protected medical terminology')
  result=re.sub(flexible,lambda _:term,result,flags=re.I)
 return result
class Translator:
 def __init__(self,pair):
  root=R/'Models/translation'/pair;self.pair=pair
  self.config=json.loads((root/'config.json').read_text())
  self.vocab=json.loads((root/'vocab.json').read_text());self.reverse={v:k for k,v in self.vocab.items()}
  self.source=spm.SentencePieceProcessor(model_file=str(root/'source.spm'));self.target=spm.SentencePieceProcessor(model_file=str(root/'target.spm'))
  opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;opts.log_severity_level=3
  self.encoder=ort.InferenceSession(str(root/'onnx/encoder_model_quantized.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
  self.decoder=ort.InferenceSession(str(root/'onnx/decoder_model_merged_quantized.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
  self.input_names=[x.name for x in self.decoder.get_inputs()];self.output_names=[x.name for x in self.decoder.get_outputs()]
 def translate(self,text,cancel=None):
  pieces=self.source.encode(text,out_type=str);ids=[self.vocab.get(p,1) for p in pieces]
  if self.pair=='en-ar':ids=[self.vocab['>>ara<<']]+ids
  ids.append(self.config['eos_token_id'])
  if len(ids)>480:raise ValueError('Translation excerpt is too long')
  tokens=np.array([ids],dtype=np.int64);mask=np.ones_like(tokens)
  hidden=self.encoder.run(None,{'input_ids':tokens,'attention_mask':mask})[0]
  cache={name:np.zeros((1,8,0,64),dtype=np.float32) for name in self.input_names if name.startswith('past_key_values.')}
  token=self.config['decoder_start_token_id'];generated=[]
  for step in range(min(400,max(80,len(ids)*4))):
   if cancel and cancel():raise InterruptedError("Translation cancelled")
   feed={'input_ids':np.array([[token]],dtype=np.int64),'encoder_attention_mask':mask,'encoder_hidden_states':hidden,'use_cache_branch':np.array([step>0],dtype=np.bool_),**cache}
   output=self.decoder.run(None,feed);logits=output[0][0,-1].copy();logits[self.config['pad_token_id']]=-np.inf
   token=int(np.argmax(logits))
   if token==self.config['eos_token_id']:break
   generated.append(token)
   for name,value in zip(self.output_names[1:],output[1:]):
    target=name.replace('present.','past_key_values.')
    if '.encoder.' not in name or step==0:cache[target]=value
  else:raise ValueError('Translation did not finish within its token budget')
  result=self.target.decode([self.reverse.get(i,'<unk>') for i in generated if i not in [self.config['pad_token_id'],self.config['eos_token_id']]])
  return result
def get(pair):
 if pair not in MODELS:MODELS[pair]=Translator(pair)
 return MODELS[pair]
def numbers(s):
 s=s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
 found=set(re.findall(r'(?<!\w)[-+]?\d+(?:\.\d+)?',s))
 words={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'واحد':1,'واحدة':1,'اثنان':2,'اثنين':2,'شهرين':2,'سنتين':2,'ثلاثة':3,'ثلاث':3,'اربعة':4,'اربع':4,'خمسة':5,'خمس':5,'ستة':6,'ست':6,'سبعة':7,'سبع':7,'ثمانية':8,'ثمان':8,'تسعة':9,'تسع':9,'عشرة':10,'عشر':10}
 for word in re.findall(r'\w+',s.lower()):
  word=word.replace('أ','ا').replace('إ','ا')
  if word.startswith('و') and (word[1:] in words or word[1:].startswith('ال')):word=word[1:]
  if word.startswith('ال') and word[2:] in words:word=word[2:]
  if word in words:found.add(str(words[word]))
 return found
def translate(text,target,scope,cancel=None,source_title=""):
 start=time.perf_counter();source='ar' if len(re.findall('[\u0600-\u06ff]',text))>len(re.findall('[A-Za-z]',text))*.5 else 'en'
 if source==target:return {'text':text,'translated':False,'cached':False,'elapsedMs':0}
 pair=source+'-'+target;key=hashlib.sha256((str(scope)+'|'+pair+'|'+VERSIONS[pair]+'|source-clauses-v21|'+RULE_REVISION+'|'+source_title+'|'+text).encode()).hexdigest()
 cached=CACHE.execute('SELECT text FROM translations WHERE cache_key=?',(key,)).fetchone()
 if cached:return {'text':cached[0],'translated':True,'cached':True,'elapsedMs':(time.perf_counter()-start)*1000}
 segments=[x.strip() for x in re.split(r'(?<!\b[A-Za-z]\.)(?<=[.!?؟])\s+|,\s+(?=(?:with|and with|at a|using|while)\b)',text) if x.strip()]
 extra={}
 stem=re.sub(r'\([^)]*\)','',source_title).strip()
 stem=re.sub(r'\b(?:blood |stool |urine )?(?:tests?|testing|levels?)$','',stem,flags=re.I).strip()
 if len(stem)>4 and len(stem.split())<=4 and not re.search(r'\b(how|and|in|for|to|with|gene|ratio)\b',stem,re.I):
  label=TOPIC_LABELS.get(source_title,stem)
  if stem.lower() not in MEDICAL_AR:extra[stem.lower()]=label
 for entity in re.findall(r'\b([A-Za-z][A-Za-z0-9-]{4,})\s+(?:is|are)\s+(?:an? )?(?:protein|enzyme|hormone|compound|substance|organism|bacterium|virus|parasite|device)\b',text,re.I):
  if entity.lower() not in MEDICAL_AR:extra[entity.lower()]=entity
 for person in re.findall(r'(?:coordinator|owner|contact|manager)\s*(?::|is)\s*([A-Z][a-z]+(?: [A-Z][a-z]+){0,3})',text):extra[person.lower()]=person
 rendered=[]
 for segment in segments:
  rendered.append(protected_sentence(get(pair),segment,target,cancel,extra))
 result=' '.join(rendered)
 if re.search(r'(?<!\w)([\w]+(?:\s+[\w]+){0,3})(?:\s+\1){2,}(?!\w)',result,re.I):raise ValueError('Translation contains a repeated phrase')
 if target=='ar':result=result.replace('عدد الدم الكامل','تعداد الدم الكامل')
 identifiers=re.findall(r'\b[A-Za-z]{1,12}[-_]\d+[A-Za-z0-9_-]*\b|\b[A-Z]{2,}_[A-Za-z0-9_]+\b',text)
 missing=[x for x in dict.fromkeys(identifiers) if x not in result]
 if missing:result+=('\nالمعرّفات كما وردت بالمصدر: ' if target=='ar' else '\nIdentifiers in the source: ')+', '.join(missing)
 if target=='ar':
  unit_aliases={'C':r'C|سي|°م|درجة مئوية|درجات مئوية','F':r'F|إف|°ف|درجة فهرنهايت|درجات فهرنهايت','mL':r'mL|مل|مليلتر|ملليلتر','mg':r'mg|ملغ|ملغم|مجم|مليغرام|ميليغرام','kg':r'kg|كغ|كغم|كيلوغرام','cm':r'cm|سم|سنتيمتر','mm':r'mm|مم|مليمتر','mg/dL':r'mg/dL|ملغ/دل|مجم/ديسيلتر','g/dL':r'g/dL|غ/دل|جم/ديسيلتر','mmol/L':r'mmol/L|مليمول/لتر|ممول/ل'}
  for quantity in re.finditer(r'(?<![\w.])(?P<num>[-+]?\d+(?:\.\d+)?)\s*(?P<unit>mmol/L|mg/dL|g/dL|mL|mg|kg|cm|mm|C|F)(?![A-Za-z])',text,re.I):
   num=quantity.group('num');unit=quantity.group('unit');canonical=next((k for k in unit_aliases if k.lower()==unit.lower()),unit);aliases=unit_aliases.get(canonical,re.escape(unit))
   pattern=r'(?<![\w.])'+re.escape(num)+r'\s*(?:'+aliases+r')(?![\w/])'
   if not re.search(pattern,result,re.I):raise ValueError('Translation did not preserve source units')
   result=re.sub(pattern,lambda _:num+' '+unit,result,flags=re.I)
 if numbers(result)!=numbers(text):raise ValueError('Translation changed source numbers')
 if re.search(r'\b(not|no|without|never|cannot|don.t|doesn.t|isn.t|aren.t|can.t|won.t|mustn.t)\b',text,re.I) and target=='ar' and not re.search(r'(?<![\u0600-\u06ff])(?:و|ف)?(?:لا|ليس|ليست|بدون|دون|غير|عدم|لم|لن)(?![\u0600-\u06ff])',result):raise ValueError('Translation dropped a negation')
 if target=='ar' and not re.search('[\u0600-\u06ff]',result):raise ValueError('Translation did not return Arabic')
 if target=='en' and len(re.findall('[\u0600-\u06ff]',result))>len(re.findall('[A-Za-z]',result))*.25:raise ValueError('Translation did not return English')
 CACHE.execute('INSERT OR REPLACE INTO translations VALUES (?,?,?)',(key,result,int(time.time())));CACHE.commit()
 return {'text':result,'translated':True,'cached':False,'elapsedMs':(time.perf_counter()-start)*1000}
