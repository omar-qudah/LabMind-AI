"""Original terminology aliases, not FAQ answers. No question/answer pairs."""
from hybrid_search import normalize
import re
CONCEPTS=[
(['الصفائح الدموية','صفائح الدم','صفائح دموية','platelet','platelets'],'platelets',['platelet']),
(['الهيموغلوبين','هيموجلوبين','هيموغلوبين','hemoglobin','haemoglobin'],'hemoglobin',['hemoglobin','haemoglobin']),
(['السكر التراكمي','سكر تراكمي','التراكمي','HbA1c','A1c'],'hemoglobin A1c HbA1c',['hba1c','a1c','glycated hemoglobin','glycosylated hemoglobin']),
(['كريات الدم الحمراء','خلايا الدم الحمراء','red blood cells','red cells','erythrocytes'],'red blood cells',['red blood cell','erythrocyte']),
(['كريات الدم البيضاء','خلايا الدم البيضاء','white blood cells','white cells','leukocytes'],'white blood cells',['white blood cell','leukocyte']),
(['الكرياتينين','كرياتينين','creatinine'],'creatinine',['creatinine']),
(['الفيريتين','فيريتين','ferritin'],'ferritin',['ferritin']),
(['فحص الدم الشامل','تعداد الدم الكامل','CBC','complete blood count'],'complete blood count CBC',['complete blood count','cbc']),
(['الغدة الدرقية','هرمون الدرق','thyroid','TSH'],'thyroid TSH',['thyroid','tsh']),
(['وظائف الكلى','وظيفة الكلى','kidney function'],'kidney function',['kidney','renal']),
(['وظائف الكبد','وظيفة الكبد','liver function'],'liver function',['liver','hepatic']),
(['الكوليسترول','كولسترول','cholesterol'],'cholesterol',['cholesterol']),
(['الدهون الثلاثية','triglycerides'],'triglycerides',['triglyceride']),
(['فيتامين د','vitamin D'],'vitamin D',['vitamin d']),
(['فيتامين ب12','vitamin B12'],'vitamin B12',['vitamin b12','cobalamin']),
(['البوتاسيوم','potassium'],'potassium',['potassium']),
(['الصوديوم','sodium'],'sodium',['sodium']),
(['الكالسيوم','calcium'],'calcium',['calcium']),
(['المغنيسيوم','magnesium'],'magnesium',['magnesium']),
(['البيليروبين','bilirubin'],'bilirubin',['bilirubin']),
(['الالبومين','albumin'],'albumin',['albumin']),
(['الفسفاتاز القلوي','alkaline phosphatase'],'alkaline phosphatase',['alkaline phosphatase']),
(['زراعة الدم','blood culture'],'blood culture',['blood culture']),
(['زراعة البول','urine culture'],'urine culture',['urine culture']),
(['فحص البول','تحليل البول','urinalysis'],'urinalysis',['urinalysis','urine test']),
(['انحلال الدم','hemolysis','haemolysis'],'hemolysis',['hemolysis','haemolysis']),
(['تخثر الدم','تجلط الدم','blood clotting'],'blood clotting',['clot','coagulation']),
(['INR','prothrombin','زمن البروثرومبين'],'prothrombin time INR',['prothrombin','inr']),
(['معايرة','المعايرة','calibration'],'calibration',['calibration','calibrat']),
(['ضبط الجودة','quality control'],'quality control',['quality control','iqcp']),
(['ضمان الجودة','quality assurance'],'quality assurance',['quality assurance','quality']),
(['IQCP','خطة ضبط جودة مخصصة'],'individualized quality control plan IQCP',['iqcp','individualized quality']),
(['السلامة الحيوية','biosafety'],'laboratory biosafety',['biosafety','biological safety']),
(['تقييم المخاطر','risk assessment'],'risk assessment',['risk assessment']),
(['التلوث','تلوث','contamination'],'contamination',['contamination','contaminat']),
(['العينات','عينة','specimen'],'specimen',['specimen','sample']),
(['صيام','الصيام','fasting'],'fasting',['fast','prepar']),
(['FHIR'],'FHIR',['fhir']),
(['HL7'],'HL7',['hl7']),
(['LIS','نظام معلومات المختبر'],'laboratory information system LIS',['laboratory information','lis']),
(['ASTM'],'ASTM',['astm']),
(['مقاومة المضادات','antibiotic resistance'],'antibiotic resistance',['resistan','susceptib']),
(['البكتيريا','بكتيريا','bacteria'],'bacteria',['bacter']),
(['الفيروسات','فيروس','virus'],'virus',['virus','viral']),
(['المناعة','immunity'],'immune system',['immun']),
(['الجلوكوز','الجلوكوز','الغلوكوز','سكر الدم','blood glucose'],'blood glucose',['glucose','blood sugar'])
]
def expand(question):
 q=normalize(question);matches=[]
 for aliases,canonical,anchors in CONCEPTS:
  if any(re.search(r'(?<!\w)(?:[وبفكل]|بال|وال|لل)?'+re.escape(normalize(a))+r'(?!\w)',q) for a in aliases):
   matches.append({'canonical':canonical,'alternatives':list(dict.fromkeys(anchors+aliases))})
 for identifier in re.findall(r'\b[A-Za-z]{1,12}[-_]\d+[A-Za-z0-9-]*\b',question):
  matches.append({'canonical':identifier,'alternatives':[identifier]})
 # A1c is more specific than generic hemoglobin: avoid reintroducing the parent concept.
 if any('HbA1c' in x['canonical'] for x in matches):matches=[x for x in matches if x['canonical']!='hemoglobin']
 return question+(' | '+'; '.join(x['canonical'] for x in matches) if matches else ''),matches
