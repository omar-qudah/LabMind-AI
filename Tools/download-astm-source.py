"""Extract original BSD-licensed implementation docstrings; never fetch restricted ASTM standards."""
import pathlib,json,urllib.request,hashlib,tarfile,io,ast,time
R=pathlib.Path(r'D:\LabMind');p=R/'Documents/source-manifest.json';rows=json.loads(p.read_text())
meta=json.load(urllib.request.urlopen('https://pypi.org/pypi/astm/0.5.0/json',timeout=60))
item=next(x for x in meta['urls'] if x['packagetype']=='sdist');url=item['url']
raw=urllib.request.urlopen(url,timeout=90).read()
if hashlib.sha256(raw).hexdigest()!=item['digests']['sha256']:raise ValueError('Source archive hash mismatch')
(R/'Documents/Originals/astm-0.5.0.tar.gz').write_bytes(raw)
parts=['# python-astm 0.5.0 authored implementation documentation']
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
 for member in archive.getmembers():
  if member.name.rsplit('/',1)[-1].upper().startswith(('LICENSE','LICENCE')):
   license=archive.extractfile(member).read().decode();(R/'Documents/Originals/astm-0.5.0-LICENSE.txt').write_text(license)
  if member.name.endswith(('/astm/codec.py','/astm/protocol.py','/astm/server.py','/astm/client.py')):
   source=archive.extractfile(member).read().decode();tree=ast.parse(source);parts.append('## '+member.name)
   for obj in [tree]+[x for x in ast.walk(tree) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]:
    text=ast.get_docstring(obj)
    if text:
     parts.extend(['### '+getattr(obj,'name','Module'),text])
content='\n\n'.join(parts)
if len(content)<1000:raise ValueError('Insufficient authored documentation')
path=R/'Documents/Originals/astm-0.5.0-authored-docstrings.md';path.write_text(content,encoding='utf-8')
row={'url':'https://pypi.org/project/astm/0.5.0/','acquisitionUrl':url,'title':'python-astm 0.5.0 protocol, records and codec authored documentation','organization':'Alexander Shorin / python-astm','license':'BSD-3-Clause; Copyright 2013 Alexander Shorin; original notice retained; docstrings extracted and reformatted only','licenseUrl':'https://python-astm.readthedocs.io/en/stable/licence.html','category':'LIS / interoperability','path':str(path),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'status':'downloaded','eligible':True,'publicationDate':'2013','version':'Historical 0.5.0 implementation; not a current ASTM standard, not manufacturer instructions','retrieved':time.strftime('%Y-%m-%d'),'error':''}
rows=[r for r in rows if r['url']!=row['url']];rows.append(row);p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print('Downloaded verified BSD source; extracted',len(content),'characters of authored docstrings',flush=True)
