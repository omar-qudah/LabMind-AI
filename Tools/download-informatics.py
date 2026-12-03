import pathlib,json,urllib.request,hashlib,time,re
R=pathlib.Path(r'D:\LabMind');p=R/'Documents/source-manifest.json';rows=json.loads(p.read_text())
jobs=[
('https://hapifhir.github.io/hapi-hl7v2/index.html','HAPI HL7 v2 implementation overview','HAPI project / University Health Network','MPL-1.1 OR GPL-3.0; original project notices retained','https://hapifhir.github.io/hapi-hl7v2/license.html','HAPI HL7 v2 implementation documentation; not the normative HL7 specification'),
('https://hapifhir.github.io/hapi-hl7v2/devbyexample.html','HAPI HL7 v2 by example: messages and transport','HAPI project / University Health Network','MPL-1.1 OR GPL-3.0; original project notices retained','https://hapifhir.github.io/hapi-hl7v2/license.html','HAPI implementation examples; verify current deployed version'),
('https://hapifhir.github.io/hapi-hl7v2/hapi-hl7overhttp/doc_hapi.html','HAPI HL7 over HTTP implementation','HAPI project / University Health Network','MPL-1.1 OR GPL-3.0; original project notices retained','https://hapifhir.github.io/hapi-hl7v2/license.html','HAPI transport implementation; not manufacturer equipment configuration'),
('https://python-astm.readthedocs.io/en/stable/protocol.html','python-astm protocol implementation: acknowledgements and flow','Alexander Shorin / python-astm','BSD-3-Clause; Copyright 2013 Alexander Shorin; notices retained','https://python-astm.readthedocs.io/en/stable/licence.html','python-astm 0.5.0 historical implementation (2013); not a current ASTM standard or device manual'),
('https://python-astm.readthedocs.io/en/stable/codec.html','python-astm message encoding, decoding and checksums','Alexander Shorin / python-astm','BSD-3-Clause; Copyright 2013 Alexander Shorin; notices retained','https://python-astm.readthedocs.io/en/stable/licence.html','python-astm 0.5.0 historical implementation (2013); not a current ASTM standard or device manual')]
for url,title,org,license,lurl,version in jobs:
 if any(r['url']==url and r['status']=='downloaded' for r in rows):continue
 try:
  raw=urllib.request.urlopen(url,timeout=90).read()
  if len(raw)<1500:raise ValueError('No substantive HTML')
  path=R/'Documents/Originals'/(hashlib.sha256(url.encode()).hexdigest()[:20]+'.html');path.write_bytes(raw)
  lp=R/'Documents/Originals'/(hashlib.sha256(lurl.encode()).hexdigest()[:20]+'-license.html')
  if not lp.exists():lp.write_bytes(urllib.request.urlopen(lurl,timeout=90).read())
  row={'url':url,'title':title,'organization':org,'license':license,'licenseUrl':lurl,'category':'LIS / interoperability','path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'status':'downloaded','eligible':True,'publicationDate':'2013' if 'python-astm' in url else '', 'version':version,'retrieved':time.strftime('%Y-%m-%d'),'error':''}
  print('Downloaded',title,flush=True)
 except Exception as e:row={'url':url,'title':title,'status':'rejected','eligible':False,'error':str(e)};print('Rejected',title,str(e),flush=True)
 rows=[r for r in rows if r['url']!=url];rows.append(row);p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
