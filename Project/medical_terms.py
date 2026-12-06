"""Original terminology aliases, not FAQ answers. No question/answer pairs."""
from hybrid_search import normalize
import re
CONCEPTS=[
(['الصفائح الدموية','صفائح الدم','صفائح دموية','platelet','platelets'],'platelets',['platelet']),
(['الهيموغلوبين','هيموجلوبين','هيموغلوبين','hemoglobin','haemoglobin'],'hemoglobin',['hemoglobin','haemoglobin']),
(['السكر التراكمي','سكر تراكمي','التراكمي','HbA1c','A1c'],'hemoglobin A1c HbA1c',['hba1c','a1c','glycated hemoglobin','glycosylated hemoglobin']),
(['كريات الدم الحمراء','خلايا الدم الحمراء','red blood cells','red cells','RBC','erythrocytes'],'red blood cells',['red blood cell','erythrocyte']),
(['كريات الدم البيضاء','خلايا الدم البيضاء','white blood cells','white cells','WBC','leukocytes'],'white blood cells',['white blood cell','leukocyte']),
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
CONCEPTS += [(['العد التفريقي', 'عد تفريقي', 'blood differential', 'differential blood count'], 'blood differential', ['blood differential', 'differential test']), (['لطاخة الدم', 'مسحة الدم', 'blood smear', 'peripheral smear'], 'blood smear', ['blood smear']), (['الخلايا الشبكية', 'شبكيات', 'reticulocyte', 'reticulocytes'], 'reticulocyte', ['reticulocyte']), (['الهيماتوكريت', 'هيماتوكريت', 'hematocrit'], 'hematocrit', ['hematocrit']), (['متوسط حجم الكرية', 'MCV', 'mean corpuscular volume'], 'mean corpuscular volume MCV', ['mcv', 'mean corpuscular volume']), (['MPV', 'متوسط حجم الصفائح'], 'mean platelet volume MPV', ['mpv', 'mean platelet volume']), (['مؤشرات كريات الدم الحمراء', 'RBC indices'], 'red blood cell indices', ['indices']), (['الكلوريد', 'chloride'], 'chloride', ['chloride']), (['البيكربونات', 'bicarbonate'], 'bicarbonate', ['bicarbonate']), (['الكهارل', 'الشوارد', 'electrolyte', 'electrolytes'], 'electrolyte', ['electrolyte']), (['الفجوة الأنيونية', 'فجوة الأنيون', 'anion gap'], 'anion gap', ['anion gap']), (['الليباز', 'ليباز', 'lipase'], 'lipase', ['lipase']), (['الأميلاز', 'اميلاز', 'amylase'], 'amylase', ['amylase']), (['العدوى البكتيرية', 'bacterial infection'], 'bacterial infection', ['bacter', 'infection']), (['مزرعة البكتيريا', 'زراعة البكتيريا', 'bacterial culture', 'bacteria culture'], 'bacteria culture', ['culture', 'bacter']), (['حساسية المضادات', 'حساسية المضادات الحيوية', 'antibiotic susceptibility', 'antibiotic sensitivity'], 'antibiotic sensitivity', ['susceptib', 'sensitivity', 'antibiotic']), (['صبغة غرام', 'صبغة جرام', 'Gram stain', 'Gram staining'], 'Gram stain', ['gram']), (['مزرعة الفطريات', 'زراعة الفطريات', 'fungal culture'], 'fungal culture', ['fung', 'culture']), (['العصيات المقاومة للحمض', 'AFB', 'acid-fast'], 'acid-fast bacilli AFB', ['acid-fast', 'afb']), (['بيوض وطفيليات', 'بيوض الطفيليات', 'ova and parasite'], 'ova and parasite', ['ova', 'parasite']), (['مصليات', 'serology'], 'antibody serology', ['serolog']), (['الأجسام المضادة', 'الاجسام المضادة', 'antibody', 'antibodies'], 'antibody', ['antibod']), (['الغلوبولينات المناعية', 'الغلوبولين المناعي', 'immunoglobulin', 'immunoglobulins'], 'immunoglobulin', ['immunoglobulin']), (['المتممة', 'complement'], 'complement', ['complement']), (['للنواة', 'ANA', 'antinuclear'], 'antinuclear ANA', ['antinuclear', 'ana']), (['الكورتيزول', 'cortisol'], 'cortisol', ['cortisol']), (['ACTH', 'adrenocorticotropic'], 'adrenocorticotropic ACTH', ['acth', 'adrenocorticotropic']), (['T4', 'thyroxine', 'الثيروكسين'], 'thyroxine T4', ['thyroxine', 't4']), (['T3', 'triiodothyronine', 'ثلاثي يودوثيرونين'], 'triiodothyronine T3', ['triiodothyronine', 't3']), (['الإنسولين', 'الانسولين', 'أنسولين', 'insulin'], 'insulin', ['insulin']), (['الكيتونات', 'ketones'], 'ketones', ['ketone']), (['النيتريت', 'nitrites', 'nitrite'], 'nitrite', ['nitrite']), (['اليوروبيلينوجين', 'urobilinogen'], 'urobilinogen', ['urobilinogen']), (['بلورات', 'البلورات', 'crystals'], 'crystals', ['crystal']), (['PTT', 'الثرومبوبلاستين', 'thromboplastin'], 'partial thromboplastin PTT', ['thromboplastin', 'ptt']), (['عوامل التخثر', 'coagulation factors', 'coagulation factor'], 'coagulation factors', ['coagulation factor', 'clotting factor']), (['دي دايمر', 'D-dimer'], 'D-dimer', ['d-dimer']), (['protein C', 'البروتين C'], 'protein C', ['protein c']), (['protein S', 'البروتين S'], 'protein S', ['protein s']), (['ALT', 'alanine', 'ألانين'], 'alanine ALT', ['alt', 'alanine']), (['AST', 'aspartate', 'أسبارتات'], 'aspartate AST', ['ast', 'aspartate']), (['BUN', 'يوريا', 'urea'], 'blood urea nitrogen BUN', ['bun', 'urea']), (['الألبومين إلى الكرياتينين', 'microalbumin creatinine', 'albumin creatinine ratio'], 'microalbumin creatinine ratio', ['creatinine', 'albumin']), (['مسحة أنفية', 'المسحة الأنفية', 'nasal swab'], 'nasal swab', ['nasal', 'swab']), (['صيانة', 'maintenance'], 'equipment maintenance', ['maintenance']), (['المجال المرجعي', 'مجال مرجعي', 'مرجعي', 'reference interval', 'reference range'], 'reference range', ['reference', 'range']), (['Observation', 'الملاحظة'], 'FHIR Observation', ['observation']), (['DiagnosticReport', 'التقرير التشخيصي'], 'FHIR DiagnosticReport', ['diagnosticreport', 'diagnostic report']), (['ServiceRequest', 'طلب خدمة'], 'FHIR ServiceRequest', ['servicerequest', 'service request']), (['MLLP'], 'MLLP', ['mllp']), (['أنبوب', 'أنابيب', 'tube'], 'tube', ['tube']), (['مجهر', 'المجهر', 'microscope'], 'microscope', ['microscope']), (['هيموليز', 'haemolysis'], 'hemolysis', ['hemolysis', 'haemolysis'])]

def expand(question):
 q=normalize(question);matches=[]
 for aliases,canonical,anchors in CONCEPTS:
  if any(re.search(r'(?<!\w)(?:[وبفكل]|بال|وال|لل)?'+re.escape(normalize(a))+r'(?!\w)',q) for a in aliases):
   matches.append({'canonical':canonical,'alternatives':list(dict.fromkeys(anchors+aliases))})
 for identifier in re.findall(r'\b[A-Za-z]{1,12}[-_]\d+[A-Za-z0-9-]*\b',question):
  matches.append({'canonical':identifier,'alternatives':[identifier]})
 # A1c is more specific than generic hemoglobin: avoid reintroducing the parent concept.
 if any('HbA1c' in x['canonical'] for x in matches):matches=[x for x in matches if x['canonical']!='hemoglobin']
 for child,parent in [('blood differential','white blood cells'),('red blood cell indices','red blood cells'),('thyroxine T4','thyroid TSH'),('triiodothyronine T3','thyroid TSH'),('microalbumin creatinine ratio','albumin'),('microalbumin creatinine ratio','creatinine')]:
  if any(x['canonical']==child for x in matches):matches=[x for x in matches if x['canonical']!=parent]
 return question+(' | '+'; '.join(x['canonical'] for x in matches) if matches else ''),matches
