import urllib.request,pathlib,json,hashlib
R=pathlib.Path(r'D:\LabMind');d=R/'Project/wwwroot/vendor';d.mkdir(parents=True,exist_ok=True)
files={'bootstrap.min.css':'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css','bootstrap.bundle.min.js':'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js','jquery.min.js':'https://code.jquery.com/jquery-3.7.1.min.js','marked.min.js':'https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js','purify.min.js':'https://cdn.jsdelivr.net/npm/dompurify@3.2.6/dist/purify.min.js'}
records=[]
for name,url in files.items():
 p=d/name
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=120).read())
 records.append({'file':name,'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});print('Downloaded',name,flush=True)
(d/'manifest.json').write_text(json.dumps(records,indent=2))
(d/'LICENSE-NOTICES.txt').write_text('Bootstrap 5.3.3 MIT; jQuery 3.7.1 MIT; marked 15.0.12 MIT; DOMPurify 3.2.6 Apache-2.0 OR MPL-2.0. Retained original notices; consult upstream repositories.')
