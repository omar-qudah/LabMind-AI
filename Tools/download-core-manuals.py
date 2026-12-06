import pathlib,json,urllib.request,hashlib,time
R=pathlib.Path(r'D:\LabMind');p=R/'Documents/source-manifest.json';rows=json.loads(p.read_text())
manuals=[
('https://iris.who.int/server/api/core/bitstreams/41034b03-94b4-4fd6-9c6b-7662117127ac/content','WHO Laboratory biosafety manual fourth edition','WHO','CC BY-NC-SA 3.0 IGO; third-party exclusions; local noncommercial education; no endorsement','https://www.who.int/publications/b/55063','Equipment / safety','2020','Fourth edition 2020'),
('https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.330-2019.pdf','NIST The International System of Units (SI), 2019 edition','NIST','US government publication; BIPM source attribution retained; local educational use','https://www.nist.gov/open/license','Clinical chemistry','2019','SP 330 2019; supersedes 2008 definitions')]
for url,title,org,license,lurl,category,date,version in manuals:
 source_url='https://www.who.int/publications/i/item/9789240011311' if org=='WHO' else url
 if any((r['url']==source_url or r.get('downloadUrl')==url or r['url']==url) and r['status']=='downloaded' for r in rows):continue
 try:
  raw=urllib.request.urlopen(url,timeout=120).read()
  if not raw.startswith(b'%PDF-'):raise ValueError('Response is not a PDF')
  path=R/'Documents/Originals'/(hashlib.sha256(url.encode()).hexdigest()[:20]+'.pdf');path.write_bytes(raw)
  row={'url':source_url,'downloadUrl':url,'title':title,'organization':org,'license':license,'licenseUrl':lurl,'category':category,'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'status':'downloaded','eligible':True,'publicationDate':date,'version':version,'retrieved':time.strftime('%Y-%m-%d'),'error':''}
  print('Downloaded',title,len(raw),flush=True)
 except Exception as e:row={'url':url,'title':title,'status':'rejected','eligible':False,'error':str(e)};print('Rejected',title,str(e),flush=True)
 rows=[r for r in rows if r['url'] not in [url,source_url]];rows.append(row);p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
