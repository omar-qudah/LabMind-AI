"""Import only the freely reusable MedlinePlus health-topic summary, not third-party link collections.
Original federal text is retained with attribution. No FAQ or evaluation answers are seeded."""
from pathlib import Path
import urllib.request,json,hashlib,time,sys
from bs4 import BeautifulSoup
R=Path('D:/LabMind');sys.path.insert(0,str(R/'Project/tests'))
from client import Client
URL='https://medlineplus.gov/calcium.html'
LICENSE_URL='https://medlineplus.gov/about/using/usingcontent/'
TITLE='Calcium: MedlinePlus Health Topic Summary'
def main():
 raw=urllib.request.urlopen(URL,timeout=30).read()
 soup=BeautifulSoup(raw,'html.parser');summary=soup.select_one('#topic-summary')
 if summary is None:raise RuntimeError('Official summary container not found; nothing imported.')
 for el in summary.select('img,script,style,iframe,video,audio'):el.decompose()
 for a in summary.select('a'):a.unwrap()
 text=summary.get_text(' ',strip=True)
 if not all(x in text for x in ['build and maintain strong bones','bones and teeth']):raise RuntimeError('Unexpected source content; inspect it before import.')
 # Extract an unchanged public-domain summary section, with attribution. Third-party article
 # lists, images, logos, external encyclopedia pages and linked journal texts are excluded.
 body=('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>'+TITLE+'</title></head><body><main><h1>'+TITLE+'</h1><p>Source: MedlinePlus, National Library of Medicine. '+URL+'</p>'+str(summary)+'</main></body></html>').encode()
 stem=hashlib.sha256(URL.encode()).hexdigest()[:20]
 folder=R/'Documents/Originals';rawpath=folder/(stem+'-raw.html');path=folder/(stem+'-summary.html')
 rawpath.write_bytes(raw);path.write_bytes(body)
 manifest=R/'Documents/source-manifest.json';old=json.loads(manifest.read_text(encoding='utf-8-sig'))
 category=next((x['category'] for x in old if x['url'].endswith('/calcium-blood-test/')),'Clinical Chemistry')
 record={'url':URL,'title':TITLE,'organization':'MedlinePlus, National Library of Medicine / NIH','license':'Public domain U.S. federal government health-topic summary; third-party link collections and images excluded','licenseUrl':LICENSE_URL,'category':category,'path':str(path),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'status':'downloaded','retrieved':'2026-12-10','publicationDate':'','version':'Health topic summary, retrieved 2026-12-10','error':'','eligible':True}
 backup=R/'Logs/comprehensive-v3/before/source-manifest-before-calcium.json'
 if not backup.exists():backup.write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf8')
 admin=Client();admin.bootstrap()
 # The normal importer reads a manifest. Restrict this transaction to this one source;
 # restore the complete accumulated manifest in finally, preserving all previous entries.
 try:
  manifest.write_text(json.dumps([record],ensure_ascii=False,indent=2),encoding='utf8')
  result=admin.call('documents/import',{},'POST')
 finally:
  merged=[x for x in old if x['url']!=URL]+[record]
  manifest.write_text(json.dumps(merged,ensure_ascii=False,indent=2),encoding='utf8')
 for _ in range(180):
  doc=next((d for d in admin.call('documents') if d['title']==TITLE),None)
  if doc and doc['status']=='Ready':break
  if doc and doc['status']=='Failed':raise RuntimeError(doc['error'])
  time.sleep(1)
 else:raise TimeoutError('Source indexing did not finish.')
 provenance={'sourceUrl':URL,'title':TITLE,'organization':record['organization'],'license':record['license'],'licenseUrl':LICENSE_URL,'retrieved':'2026-12-10','originalDownloadedBytes':len(raw),'originalSha256':hashlib.sha256(raw).hexdigest(),'importedSummaryBytes':len(body),'importedSha256':record['sha256'],'originalSummaryRecords':1,'importedDocuments':1,'rejectedSummaryRecords':0,'excluded':'Third-party article/link collections, images, logos, scripts and linked pages; no evaluation questions or answers imported.','documentId':doc['id'],'indexedChunks':doc['chunks'],'importApiResult':result}
 out=R/'Project/knowledge-imports/calcium-summary.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps(provenance,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
