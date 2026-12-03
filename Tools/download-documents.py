"""Acquire only explicitly reusable educational texts, preserving originals and provenance."""
import pathlib,urllib.request,urllib.parse,json,re,time,hashlib,sys
from html.parser import HTMLParser
R=pathlib.Path(r'D:\LabMind');dest=R/'Documents/Originals';dest.mkdir(parents=True,exist_ok=True)
limit=int(sys.argv[1]) if len(sys.argv)>1 else 25
manifest=R/'Documents/source-manifest.json'
records=json.loads(manifest.read_text()) if manifest.exists() else []
byurl={r['url']:r for r in records}
exclusions=json.loads((R/'Tools/source-exclusions.json').read_text())['excludedTitles'] if (R/'Tools/source-exclusions.json').exists() else []
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='a' and 'href' in a:self.links.append(a['href'])
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'LabMind-Educational-Local-Research/1.0 (source-attributed; noncommercial)'})
 with urllib.request.urlopen(req,timeout=90) as r:return r.read()
def category(title):
 t=title.lower()
 groups=[('Hematology / CBC',['blood count','platelet','hematocrit','hemoglobin','red blood','white blood','reticulocyte','blood smear','iron test']),('Liver / kidney',['liver','kidney','creatinine','bilirubin','albumin','glomerular','urea','metabolic panel']),('Lipids / diabetes',['glucose','diabetes','cholesterol','lipid','triglyceride','a1c','insulin','ketone']),('Immunology / serology',['antibody','antibodies','immune','immuno','allerg','serolog']),('Microbiology / susceptibility',['culture','bacteria','virus','viral','fungal','parasite','susceptibility','infection','gram stain','pcr']),('Hormones / thyroid',['hormone','thyroid','tsh','cortisol','testosterone','estrogen']),('Urinalysis',['urine','urinalysis']),('Coagulation',['coagul','prothrombin','clotting','d-dimer','thromboplastin']),('Specimens / blood collection',['sample','specimen','blood test','collection']),('Clinical chemistry',['electrolyte','sodium','potassium','calcium','magnesium','phosphate'])]
 for cat,words in groups:
  if any(w in t for w in words):return cat
 return 'General laboratory'
priorities=['complete-blood-count-cbc','comprehensive-metabolic-panel-cmp','basic-metabolic-panel-bmp','blood-differential','blood-smear','hematocrit-test','hemoglobin-test','platelet-tests','reticulocyte-count','liver-function-tests','creatinine-test','glomerular-filtration-rate-gfr-test','blood-glucose-test','hemoglobin-a1c-hba1c-test','cholesterol-levels','thyroid-tests','urinalysis','prothrombin-time-test-and-inr-ptinr','partial-thromboplastin-time-ptt-test','how-to-understand-your-lab-results','how-to-prepare-for-a-lab-test','antibiotic-sensitivity-test','bacteria-culture-test','blood-culture','gram-stain']
index='https://medlineplus.gov/lab-tests/'
parser=Links();parser.feed(fetch(index).decode())
urls=[index+s+'/' for s in priorities]+[urllib.parse.urljoin(index,x) for x in parser.links]
urls=list(dict.fromkeys(u.split('#')[0] for u in urls if re.match(r'^https://medlineplus.gov/lab-tests/[^/]+/$',u)))
extra=[
('https://hl7.org/fhir/R5/overview.html','HL7 FHIR overview','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://hl7.org/fhir/R5/diagnostics-module.html','FHIR diagnostics module','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://hl7.org/fhir/R5/observation.html','FHIR Observation','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://hl7.org/fhir/R5/diagnosticreport.html','FHIR DiagnosticReport','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://hl7.org/fhir/R5/specimen.html','FHIR Specimen','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://hl7.org/fhir/R5/servicerequest.html','FHIR ServiceRequest','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://hl7.org/fhir/R5/observation-vitalsigns.html','FHIR vital signs and units','HL7','CC0 1.0','https://hl7.org/fhir/R5/license.html','LIS / interoperability'),
('https://www.cdc.gov/clinical-standardization-programs/about/what-is-standardization.html','Laboratory test standardization','CDC','US government text; excludes third-party material','https://www.cdc.gov/other/agencymaterials.html','Quality / calibration'),
('https://www.cdc.gov/lab-quality/php/about/','Laboratory quality','CDC','US government text; excludes third-party material','https://www.cdc.gov/other/agencymaterials.html','Quality / calibration'),
('https://www.cdc.gov/dpdx/diagnosticprocedures/serum/safety.html','Serum and plasma specimen safety','CDC','US government text; excludes third-party material','https://www.cdc.gov/other/agencymaterials.html','Equipment / safety'),
('https://www.cms.gov/Regulations-and-Guidance/Legislation/CLIA/Downloads/6065bk.pdf','CLIA calibration and calibration verification brochure','CMS','US government text','https://www.cms.gov/about-cms/web-policies-important-links','Quality / calibration'),
('https://www.fda.gov/media/73935/download','ORA Laboratory Manual Equipment revision 2019','FDA','US government text; historical revision; verify current procedures','https://www.fda.gov/about-fda/contact-fda/fda-website-policies','Equipment / safety'),
('https://iris.who.int/bitstream/handle/10665/337956/9789240011311-eng.pdf','WHO Laboratory biosafety manual fourth edition 2020','WHO','CC BY-NC-SA 3.0 IGO; third-party exclusions; no endorsement','https://www.who.int/publications/b/55063','Equipment / safety')]
jobs=[(u,'','MedlinePlus, National Library of Medicine','Public domain US government medical test text; references excluded','https://medlineplus.gov/about/using/usingcontent/','') for u in urls]
# Initial stage is 20 laboratory tests + five laboratory quality/interoperability sources.
if limit<=30:jobs=jobs[:20]+extra[:2]+extra[7:10]
else:
 selected=extra+jobs[:max(0,limit-len(extra))]
 additional=[j for j in jobs if any(w in j[0] for w in ['thyroid','tsh-','t3-','t4-','urine','urinal','white-blood','red-blood','protein','sputum','stool','prepare-for','laboratory','sensitivity','culture','vitamin'])]
 jobs=selected+additional[:50]
 jobs.extend([
 ('https://www.cms.gov/Regulations-and-Guidance/Legislation/CLIA/Downloads/IQCP-Workbook.pdf','Developing an Individualized Quality Control Plan (IQCP): A step-by-step guide','CMS / CDC','US government text; examples are educational, not universal procedures','https://www.cms.gov/medicare/health-safety-standards/clinical-laboratory-improvement-amendments-clia/resources-support','Quality / calibration'),
 ('https://www.fda.gov/media/187901/download','FDA Regulatory Testing Laboratory Manual of Quality Policies revision 07 July 2025','FDA','US government text; regulatory testing context; verify current procedures','https://www.fda.gov/about-fda/contact-fda/fda-website-policies','Quality / calibration'),
 ('https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1030','OSHA bloodborne pathogens standard: occupational exposure','OSHA','US government regulatory text; US jurisdiction','https://www.osha.gov/copyright','Equipment / safety')])
 jobs=list({j[0]:j for j in jobs}.values())
for url,title,org,license,lurl,cat in jobs:
 if url in byurl and byurl[url]['status']=='downloaded' and pathlib.Path(byurl[url]['path']).exists():continue
 try:
  raw=fetch(url);pdf=raw.startswith(b'%PDF-');ext='.pdf' if pdf else '.html'
  if not pdf:
   html=raw.decode('utf-8',errors='replace')
   match=re.search(r'<h1[^>]*>(.*?)</h1>',html,re.S|re.I) or re.search(r'<title>(.*?)</title>',html,re.S|re.I)
   if match:title=__import__('html').unescape(re.sub('<[^>]*>','',match[1])).strip()
   if len(raw)<1000 or 'Page Not Found' in title:raise ValueError('Not a substantive document')
  name=hashlib.sha256(url.encode()).hexdigest()[:20]+ext;p=dest/name;p.write_bytes(raw)
  dates=re.findall(r'(?:dateModified|datePublished)["\\s:]+["\\s]*([0-9]{4}-[0-9]{2}-[0-9]{2})',raw.decode('utf-8',errors='ignore'))
  row={'url':url,'title':title,'organization':org,'license':license,'licenseUrl':lurl,'category':cat or category(title),'path':str(p),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'status':'downloaded','retrieved':time.strftime('%Y-%m-%d'),'publicationDate':dates[0] if dates else ('2020' if org=='WHO' else ''),'version':'FHIR R5 5.0.0' if org=='HL7' else '','error':''}
  print('Downloaded',title,flush=True)
 except Exception as e:
  row={'url':url,'title':title,'status':'rejected','error':str(e)};print('Rejected',url,str(e),flush=True)
 row['eligible']=row.get('title') not in exclusions
 if not row['eligible']:row['validationNote']='Out of scope: primarily non-laboratory examination, imaging or behavioral screening'
 if url in byurl:records.remove(byurl[url])
 records.append(row);byurl[url]=row
 manifest.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 time.sleep(.25)
print('COMPLETE',sum(r['status']=='downloaded' for r in records),'documents; rejected',sum(r['status']=='rejected' for r in records),flush=True)
