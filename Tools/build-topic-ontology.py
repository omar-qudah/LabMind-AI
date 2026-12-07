import pathlib,json,re,ast
R=pathlib.Path(r'D:\LabMind')
catalog=json.loads((R/'Logs/answer-upgrade/catalog.json').read_text(encoding='utf-8'))
labels=[]
for line in (R/'Project/topic-labels.tsv').read_text(encoding='utf-8').splitlines():
 en,ar=line.split('|',1);pattern=en if '.*' in en else re.escape(en)
 labels.append((pattern,ar.split(';')))
tree=ast.parse((R/'Project/local_translation.py').read_text(encoding='utf-8'));terms={}
for n in tree.body:
 if isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id=='MEDICAL_AR' for v in n.targets):terms.update(ast.literal_eval(n.value))
 if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Name) and n.value.func.value.id=='MEDICAL_AR' and n.value.func.attr=='update' and isinstance(n.value.args[0],ast.Dict):terms.update(ast.literal_eval(n.value.args[0]))
out=[]
for d in catalog:
 title=d['title'];aliases=[title];plain=re.sub(r'\([^)]*\)','',title).strip();stem=re.sub(r'\b(?:blood )?(?:tests?|levels?)$','',plain,flags=re.I).strip()
 if len(stem)>3:aliases.append(stem)
 for paren in re.findall(r'\(([^)]*)\)',title):aliases.extend(x.strip() for x in paren.split(',') if re.fullmatch(r'[A-Za-z0-9/-]{2,15}',x.strip()))
 matched=[]
 for pattern,ar in labels:
  if re.search(r'(?<![A-Za-z])(?:'+pattern+r')s?(?![A-Za-z])',title,re.I):aliases.extend(ar);matched.append((len(pattern),ar))
 for en,ar in terms.items():
  if len(en)>3 and en not in ['protein','proteins','tissue','tissues','bacteria','bacterial','blood cells'] and re.search(r'\b'+re.escape(en)+r'\b',title,re.I):aliases.append(ar)
 extra={'Hemoglobin A1C (HbA1c) Test':['HbA1c','A1c'],'Hemoglobin Test':['Hb'],'Red Blood Cell (RBC) Count':['RBC','red blood cell count'],'White Blood Count (WBC)':['WBC','white blood cells']}
 aliases.extend(extra.get(title,[]))
 for name,ar in [('Observation','مورد الملاحظة'),('Specimen','مورد العينة'),('DiagnosticReport','التقرير التشخيصي'),('ServiceRequest','طلب الخدمة')]:
  if re.search(r'\bResource '+name+r'\b',title,re.I):aliases.extend([name,'FHIR '+name,ar]);matched.append((100,[ar]))
 label=max(matched,key=lambda x:x[0])[1][0] if matched else title
 out.append(dict(title=title,aliases=list(dict.fromkeys(aliases)),arabicLabel=label,url=d['url']))
(R/'Project/topic-ontology.json').write_bytes((json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print('TOPICS',len(out))
