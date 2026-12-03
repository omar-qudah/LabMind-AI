"""Use the supported NCBI BioC API. The old OA package API retired in August 2026."""
import urllib.request,json,pathlib,hashlib,time,html,re
R=pathlib.Path(r'D:\LabMind');manifest=R/'Documents/source-manifest.json';records=json.loads(manifest.read_text())
for pmcid,category in [('PMC8495619','Specimens / blood collection'),('PMC4390703','Specimens / blood collection'),('PMC8294434','Quality / calibration')]:
 url='https://pmc.ncbi.nlm.nih.gov/articles/'+pmcid+'/'
 if any(r['url']==url and r['status']=='downloaded' for r in records):continue
 try:
  api='https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/'+pmcid+'/unicode'
  raw=urllib.request.urlopen(api,timeout=90).read();collection=json.loads(raw)[0];doc=collection['documents'][0];license=doc['infons'].get('license','')
  if not license.startswith('CC BY') or 'ND' in license:raise ValueError('License not suitable: '+license)
  passages=doc['passages'];front=passages[0];title=front['text'];meta=front.get('infons',{});ltext=meta.get('license','')
  if not ltext:raise ValueError('Missing article license statement')
  authors=[v.replace('surname:','').replace('given-names:','').replace(';',', ') for k,v in meta.items() if k.startswith('name_')]
  (R/'Documents/Originals'/f'{pmcid}.bioc.json').write_bytes(raw)
  parts=['<html><body><main><h1>'+html.escape(title)+'</h1><p>Authors: '+html.escape('; '.join(authors))+'</p>'];last=None
  for p in passages[1:]:
   inf=p.get('infons',{});section=inf.get('section_type','')
   if section in ['REF','SUPPL','COMP_INT','AUTH_CONT','ACK_FUND','TABLE','FIG']:continue
   if section!=last:parts.append('<h2>'+html.escape(section.title())+'</h2>');last=section
   if p.get('text'):parts.append('<p>'+html.escape(p['text'])+'</p>')
  parts.append('</main></body></html>');content='\n'.join(parts).encode();path=R/'Documents/Originals'/f'{pmcid}.html';path.write_bytes(content)
  row={'url':url,'acquisitionUrl':api,'title':title,'organization':'PubMed Central · '+('; '.join(authors)),'license':license+'; local noncommercial education; article text only, third-party illustrations excluded','licenseStatement':ltext,'licenseUrl':url+'#permissions','category':category,'path':str(path),'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest(),'status':'downloaded','retrieved':time.strftime('%Y-%m-%d'),'publicationDate':meta.get('year',''),'version':'Peer-reviewed research; study-specific findings, not universal thresholds','error':''}
  print('Downloaded licensed article',pmcid,title,license,flush=True)
 except Exception as e:row={'url':url,'title':pmcid,'status':'rejected','error':str(e)};print('Rejected',pmcid,str(e),flush=True)
 records=[r for r in records if r['url']!=url];records.append(row);manifest.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');time.sleep(1)
