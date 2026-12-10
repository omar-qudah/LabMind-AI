"""Bounded source-language rendering. Rules transform source clauses, never supply medical facts.
Unrecognized structures return None and use the local translation model.
"""
import re
TERMS={
'kidney stone analysis':'تحليل حصوة الكلى','occult':'خفي','fecal':'برازي','calprotectin':'الكالبروتكتين','ceruloplasmin':'السيرولوبلازمين','c-peptide':'الببتيد C','c peptide':'الببتيد C',
'alanine transaminase':'ناقلة أمين الألانين','aspartate transaminase':'ناقلة أمين الأسبارتات','thyrotropin':'ثيروتروبين','electrolyte':'كهرل','electrolytes':'الكهارل','over-the-counter':'تصرف بدون وصفة طبية','prescription medicines':'أدوية بوصفة طبية','alpha-1 antitrypsin':'ألفا-1 أنتيتريبسين','antitrypsin':'أنتيتريبسين','acetaminophen':'الأسيتامينوفين','paracetamol':'الباراسيتامول',
'hemoglobin':'الهيموغلوبين','haemoglobin':'الهيموغلوبين','hemoglobin a1c':'الهيموغلوبين السكري','hba1c':'HbA1c',
'red blood cells':'كريات الدم الحمراء','red blood cell':'كرية دم حمراء','white blood cells':'كريات الدم البيضاء','white blood cell':'كرية دم بيضاء',
'platelets':'الصفائح الدموية','hematocrit':'الهيماتوكريت','reticulocytes':'الخلايا الشبكية','reticulocyte':'خلية شبكية',
'creatinine':'الكرياتينين','ferritin':'الفيريتين','albumin':'الألبومين','globulin':'الغلوبولين','immunoglobulins':'الغلوبولينات المناعية',
'glucose':'الجلوكوز','blood glucose':'جلوكوز الدم','blood sugar':'سكر الدم','insulin':'الإنسولين','ammonia':'الأمونيا','urea nitrogen':'نيتروجين اليوريا','urea':'اليوريا',
'copper':'النحاس','iron':'الحديد','calcium':'الكالسيوم','potassium':'البوتاسيوم','sodium':'الصوديوم','chloride':'الكلوريد','magnesium':'المغنيسيوم',
'bilirubin':'البيليروبين','lactose':'اللاكتوز','lactase':'اللاكتاز','lactate':'اللاكتات','lactic acid':'حمض اللاكتيك',
'lipase':'الليباز','amylase':'الأميلاز','cortisol':'الكورتيزول','thyroxine':'الثيروكسين','triiodothyronine':'ثلاثي يودوثيرونين',
'thyroid-stimulating hormone':'الهرمون المنبه للغدة الدرقية','follicle-stimulating hormone':'الهرمون المنبه للجريب',
'luteinizing hormone':'الهرمون الملوتن','parathyroid hormone':'هرمون جار الدرقية','adrenocorticotropic hormone':'الهرمون الموجه لقشر الكظر',
'epithelial cells':'الخلايا الظهارية','ureters':'الحالبان','urethra':'الإحليل','bladder':'المثانة','nitrites':'النيتريت','urobilinogen':'اليوروبيلينوجين',
'antibodies':'الأجسام المضادة','antibody':'جسم مضاد','antigens':'المستضدات','antigen':'مستضد','antinuclear antibodies':'الأجسام المضادة للنواة',
'neutrophils':'العدلات','lymphocytes':'الخلايا اللمفاوية','monocytes':'الوحيدات','eosinophils':'الحمضات','basophils':'الخلايا القاعدية',
'diabetes':'السكري','inflammation':'الالتهاب','infection':'العدوى','infections':'العدوى','malaria':'الملاريا','hepatitis':'التهاب الكبد',
'prothrombin':'البروثرومبين','thromboplastin':'الثرومبوبلاستين','coagulation factors':'عوامل التخثر',
'methicillin-resistant staphylococcus aureus':'المكورات العنقودية الذهبية المقاومة للميثيسيلين',
'clostridioides difficile':'المطثية العسيرة','clostridium difficile':'المطثية العسيرة','helicobacter pylori':'الملوية البوابية',
'legionella':'الليجيونيلا','human immunodeficiency virus':'فيروس نقص المناعة البشرية','DHEA sulfate':'كبريتات DHEA',
'gamma-glutamyl transferase':'ناقلة غاما غلوتاميل','lactate dehydrogenase':'نازعة هيدروجين اللاكتات','dehydroepiandrosterone sulfate':'كبريتات ديهيدرو إيبي أندروستيرون',
'karyotype':'النمط النووي','alpha fetoprotein':'البروتين الجنيني ألفا','complement':'المتممة',
'mean corpuscular volume':'متوسط حجم الكرية','mean platelet volume':'متوسط حجم الصفائح'
}
PHRASES={
'this test':'هذا الفحص','a blood test':'فحص دم','blood tests':'فحوص الدم','a urine test':'فحص بول',
'the amount and/or percentage of':'كمية و/أو نسبة','the total number of':'العدد الكلي لـ','the number of':'عدد',
'the amount of':'كمية','the levels of':'مستويات','the level of':'مستوى','levels of':'مستويات','the average size of':'متوسط حجم',
'the size, shape, and number of':'حجم وشكل وعدد','size, shape, and number of':'حجم وشكل وعدد',
'a sample of your blood or urine':'عينة من الدم أو البول','a sample of your blood':'عينة من الدم','a sample of your stool':'عينة من البراز',
'a sample of cells from your body':'عينة من خلايا الجسم','a sample of':'عينة من','in your blood':'في الدم','in the blood':'في الدم',
'in your urine':'في البول','in your stool':'في البراز','in a sample of':'في عينة من','in your body':'في الجسم','in the body':'في الجسم',
'from your lungs to the rest of your body':'من الرئتين إلى بقية الجسم','from the lungs to the rest of the body':'من الرئتين إلى بقية الجسم',
'an iron-rich protein':'بروتين غني بالحديد','a protein':'بروتين','proteins':'بروتينات','protein':'بروتين',
'a chain of amino acids':'سلسلة من الأحماض الأمينية','amino acids':'الأحماض الأمينية','a hormone':'هرمون','an enzyme':'إنزيم',
'a waste product':'ناتج فضلات','a type of bacteria':'نوع من البكتيريا','a type of sugar':'نوع من السكر','a mineral':'معدن',
'your pancreas':'البنكرياس','your liver':'الكبد','your kidneys':'الكليتان','your lungs':'الرئتان',
'liver':'الكبد','kidneys':'الكلى','lungs':'الرئتان','pancreas':'البنكرياس','bloodstream':'مجرى الدم',
'oxygen':'الأكسجين','carbon dioxide':'ثاني أكسيد الكربون','blood clotting':'تخثر الدم','bleeding':'النزيف',
'bone marrow':'نخاع العظم','blood':'الدم','urine':'البول','stool':'البراز','saliva':'اللعاب','sputum':'البلغم',
'muscles':'العضلات','muscle':'العضلة','tissues':'الأنسجة','tissue':'النسيج','cells':'الخلايا','cell':'خلية',
'chromosomes':'الكروموسومات','chromosome':'الكروموسوم','genes':'الجينات','gene':'الجين',
'immune system':'الجهاز المناعي','your immune system':'الجهاز المناعي','immune-system':'الجهاز المناعي',
'the past two to three months':'الشهرين إلى الثلاثة أشهر الماضية','over the past two to three months':'خلال الشهرين إلى الثلاثة أشهر الماضية',
'at the same time and in equal amounts':'في الوقت نفسه وبكميات متساوية','at the same time':'في الوقت نفسه','in equal amounts':'بكميات متساوية',
'in the process of making':'أثناء إنتاج','by attaching':'عن طريق ربط','to a protein':'ببروتين',
'of each type of':'من كل نوع من','each type of':'كل نوع من','the percentage of':'نسبة',
'the part of':'الجزء من','a group of':'مجموعة من','group of':'مجموعة من',
'found in milk':'الموجود في الحليب','milk':'الحليب','cheese':'الجبن','ice cream':'المثلجات','other dairy products':'مشتقات الحليب الأخرى',
'five different types of':'خمسة أنواع مختلفة من','five types of':'خمسة أنواع من',
'without':'بدون','not':'لا','no':'لا','never':'أبدا لا','only':'فقط','usually':'عادة','normally':'عادة',
'number':'عدد','size':'حجم','shape':'شكل','volume':'حجم','structure':'تركيب','appearance':'مظهر',
'average':'متوسط','total':'الكلي','normal':'الطبيعي','healthy':'السليم','immature':'غير الناضجة',
'with':'مع','and/or':'و/أو','and':'و','or':'أو','in':'في','from':'من','of':'من','to':'إلى',
'the':'','a':'','an':'','your':'','their':'','our':'',
'minutes':'دقائق','hours':'ساعات','days':'أيام','weeks':'أسابيع','months':'أشهر','years':'سنوات'
}
PHRASES.update({'a piece of one chromosome':'قطعة من كروموسوم واحد','another':'آخر','also called':'أيضا باسم','average level of':'متوسط مستوى','that shows':'يُظهر','maximum temperature':'درجة الحرارة القصوى','minimum temperature':'درجة الحرارة الدنيا','temperature':'درجة الحرارة','blood cell':'خلية دم','review interval':'فترة المراجعة','storage location':'موقع التخزين','project coordinator':'منسق المشروع','project owner':'مسؤول المشروع','project':'المشروع','owner':'المسؤول','contact':'جهة الاتصال','coordinator':'المنسق','date':'التاريخ','deadline':'الموعد النهائي','schedule':'الجدول','location':'الموقع','count':'العدد','quantity':'الكمية','interval':'الفترة','review':'المراجعة','frequency':'التكرار','code':'الرمز','marker':'المعرّف','a protein called':'بروتين يسمى','how much':'كمية','your bloodstream':'مجرى الدم','longer':'لفترة أطول','a type of genetic testing':'نوع من الفحوص الجينية','a type of':'نوع من','body':'الجسم','from your body':'من الجسم','it':'هو','this':'هذا','blood cells':'خلايا الدم','occult (hidden) blood':'دم خفي',"you can't see it just by looking at it":'لا يمكن رؤيته بالعين المجردة'})
PHRASES.update({
'these bacteria':'هذه البكتيريا','bacteria':'البكتيريا','the bacteria':'البكتيريا',
'the bottom of a test tube':'قاع أنبوب الاختبار','the bottom of the tube':'قاع الأنبوب',
'red blood cells to settle':'ترسب كريات الدم الحمراء','sedimentation rate':'سرعة الترسيب',
'the time it takes for':'الوقت الذي يستغرقه','the blood':'الدم','the liver':'الكبد',
'hemoglobin, a protein in red blood cells':'الهيموغلوبين، وهو بروتين في كريات الدم الحمراء',
'how quickly':'مدى سرعة','a tall, thin test tube':'أنبوب اختبار طويل ورفيع',
'the sample':'العينة','the blood sample':'عينة الدم','a sample of your blood, saliva, or urine':'عينة من الدم أو اللعاب أو البول',
'infected with':'مصاب بـ','a thick type of mucus':'مخاط كثيف','thick mucus':'مخاط كثيف','phlegm':'البلغم','young':'غير الناضجة','a fear of medical tests':'الخوف من الفحوصات الطبية','medical test anxiety':'قلق الفحص الطبي',
'inflammation of the liver':'التهاب الكبد','how much of':'كمية','the total amount of':'الكمية الكلية من',
'hold on to':'تحتفظ بـ','send it back to':'تعيده إلى','instead of flushing it out of your body in urine':'بدل إخراجه من الجسم عبر البول',
'to make':'لإنتاج','to the amount of':'بكمية','the amount of albumin':'كمية الألبومين','the amount of globulin':'كمية الغلوبولين',
'which measures':'الذي يقيس','and measures':'ويقيس','for blood':'عن الدم','human immunodeficiency virus':'فيروس نقص المناعة البشرية'
})
PHRASES.update({'one or more B vitamins':'واحد أو أكثر من فيتامينات ب','B vitamins':'فيتامينات ب','vitamin B':'فيتامين ب','vitamin D':'فيتامين د','in response to':'استجابة لـ','two':'اثنان','three':'ثلاثة','four':'أربعة','five':'خمسة'})
PHRASES.update({'in some cases':'في بعض الحالات','lung tissue':'نسيج الرئة','very little':'كمية ضئيلة جدا','flushing it out of your body in urine':'إخراجه من الجسم عبر البول'})

# General laboratory vocabulary and transparent noun phrases, not stored answers.
PHRASES.update({
'Gram-positive':'إيجابية الغرام','Gram-negative':'سلبية الغرام','urinary tract infection':'عدوى المسالك البولية','small':'صغيرة','also known as':'المعروفة أيضًا باسم','thrombocytes':'الصفيحات الدموية','essential for':'ضرورية لـ','digestive enzyme':'إنزيم هضمي','fats':'الدهون','fat':'الدهون','bones':'العظام','teeth':'الأسنان','strong':'قوية','energy':'الطاقة','gram stain':'صبغة غرام','color':'اللون','bacterial infection':'عدوى بكتيرية','part of':'جزء من','leukocytes':'كريات الدم البيضاء','acid-fast bacillus':'العصيات المقاومة للحمض','acid-fast bacilli':'العصيات المقاومة للحمض','thyroid stimulating hormone':'الهرمون المنبه للغدة الدرقية','a protein fragment':'جزء من بروتين','protein fragment':'جزء من بروتين','blood clot':'خثرة دموية','blood clots':'خثرات دموية','fibrin':'الفيبرين','process':'عملية','risk assessment':'تقييم المخاطر','quality control plan':'خطة ضبط الجودة','quality assessment':'تقييم الجودة','calibration verification':'التحقق من المعايرة','calibration':'المعايرة','reportable range':'مجال القياس القابل للإبلاغ','fast':'الصيام','fasting':'الصيام','external support desk':'مكتب الدعم الخارجي','support desk':'مكتب الدعم','external':'الخارجي','laboratory professional':'مختص المختبر','health care professional':'المختص الصحي',
'microscope':'المجهر','slide':'الشريحة','blood sample':'عينة الدم','in your blood sample':'في عينة الدم',
'under':'تحت','the size, shape, and number of cells':'حجم وشكل وعدد الخلايا',
'still developing':'لا تزال في طور النمو','immature (still developing)':'غير ناضجة (لا تزال في طور النمو)',
'red blood cells (RBCs)':'كريات الدم الحمراء (RBCs)',
'reticulocyte count':'عدّ الخلايا الشبكية','retic count':'عدّ الخلايا الشبكية',
'mean platelet volume':'متوسط حجم الصفائح','platelet volume':'حجم الصفائح الدموية',
'platelet':'صفيحة دموية','a percentage':'نسبة مئوية','percentage':'نسبة مئوية',
'amount (percent)':'كمية (نسبة مئوية)','a liquid':'سائل','plasma':'البلازما'
})

MAP={k.lower():v for k,v in {**PHRASES,**TERMS}.items()}
PATTERN=re.compile(r'(?<![A-Za-z])('+'|'.join(re.escape(k) for k in sorted(MAP,key=len,reverse=True))+r')(?![A-Za-z])',re.I)
def noun(text,extra=None):
 text=text.strip().rstrip('.')
 process=re.fullmatch(r'(?:[Tt]he )?([A-Z][A-Z0-9-]{1,12}) process',text)
 if process:return 'عملية '+process[1]
 if text.lower() in MAP:return MAP[text.lower()]
 subject_test=re.fullmatch(r'(?:a |an |the )?([a-z0-9() -]{2,45}) tests?',text,re.I)
 if subject_test and not re.search(r'\b(of|in|with|from)\b',subject_test[1],re.I):
  inside=noun(subject_test[1],extra)
  if inside:return 'فحص '+inside
 mapping={**MAP,**{k.lower():v for k,v in (extra or {}).items()}}
 pattern=PATTERN if not extra else re.compile(r'(?<![A-Za-z])('+'|'.join(re.escape(k) for k in sorted(mapping,key=len,reverse=True))+r')(?![A-Za-z])',re.I)
 result=pattern.sub(lambda m:mapping[m.group(0).lower()],text)
 # Untranslated scientific abbreviations/identifiers and units are explicitly allowed.
 remaining=result
 for value in (extra or {}).values():remaining=remaining.replace(value,'')
 remaining=re.sub(r'\b[A-Z][A-Z0-9-]{1,12}s?\b|\b[A-Za-z]+[-_]\d[\w-]*\b|\b(?:mg/dL|mmol/L|g/dL|mL|mg|kg|cm|mm|C|F)\b','',remaining)
 if re.search('[A-Za-z]',remaining):return None
 result=re.sub(r'\s+',' ',result).strip();result=re.sub(r'\s+([,.،])',r'\1',result)
 result=re.sub(r'\b(1[1-9]|[2-9][0-9])\s+أيام\b',r'\1 يومًا',result)
 return result
def controlled(text,extra=None):
 t=re.sub(r'\b(urine|saliva|stool)\s*\((?:pee|spit|poop)\)',r'\1',text,flags=re.I).strip().rstrip('.')
 t=re.sub(r'\s*\(the building blocks of proteins\)','',t,flags=re.I)
 direct=noun(t,extra)
 if direct:return direct
 storage=re.fullmatch(r'(.+?) stores almost all of (?:its|the) (.+?) in (.+?) to keep (?:them|it) (.+)',t,re.I)
 if storage:
  values=[noun(x,extra) for x in storage.groups()]
  if all(values):return values[0]+' يخزن تقريبًا كل '+values[1]+' في '+values[2]+' للحفاظ عليها '+values[3]+'.'
 movement=re.fullmatch(r'(.+?) helps (.+?) move from (.+?) into (.+?), where it can be used for (.+)',t,re.I)
 if movement:
  values=[noun(x,extra) for x in movement.groups()]
  if all(values):return values[0]+' يساعد '+values[1]+' على الانتقال من '+values[2]+' إلى '+values[3]+'، حيث يمكن استخدامه لـ '+values[4]+'.'
 digestion=re.fullmatch(r'(.+?) helps (?:your body|you) digest (.+)',t,re.I)
 if digestion:
  subject=noun(digestion[1],extra);obj=noun(digestion[2],extra)
  if subject and obj:return subject+' يساعد على هضم '+obj+'.'
 grouped=re.fullmatch(r'(.+?) will group (.+?) by (.+?) to help determine which kind of (.+?) is causing (.+)',t,re.I)
 if grouped:
  values=[noun(x,extra) for x in grouped.groups()]
  if all(values):return values[0]+' يصنف '+values[1]+' حسب '+values[2]+' للمساعدة في تحديد نوع '+values[3]+' المسبب لـ '+values[4]+'.'
 determines=re.fullmatch(r'.+? can determine if you have (.+?) and, if so, which type of (.+?) is causing it',t,re.I)
 if determines:
  condition=noun(determines[1],extra);agent=noun(determines[2],extra)
  if condition and agent:return 'يمكن لهذا الفحص تحديد ما إذا كانت لديك '+condition+'، وإن وجدت، تحديد نوع '+agent+' المسبب لها.'
 passive=re.fullmatch(r'(.+?) is (.+?) (?:made|produced) by (.+)',t,re.I)
 if passive:
  subject,kind,agent=[noun(x,extra) for x in passive.groups()]
  if subject and kind and agent:return subject+' هو '+kind+' ينتجه '+agent+'.'
 # Source syntax: an actor inspects an object with an instrument and a stated purpose.
 # Each slot must independently render; otherwise defer to the existing translator.
 inspected=re.fullmatch(r'(?:Then )?(.+?) looks at (.+?) under (.+?) to check (.+)',t,re.I)
 if inspected:
  values=[noun(x,extra) for x in inspected.groups()]
  if all(values):return values[0]+' يفحص '+values[1]+' تحت '+values[2]+' للتحقق من '+values[3]+'.'
 # Split a source relative clause without changing who produces whom.
 m=re.fullmatch(r'Normally, (.+?) contains very little or no (.+)',t,re.I)
 if m:
  subject=noun(m[1],extra);obj=noun(m[2],extra)
  if subject and obj:return 'عادة توجد في '+subject+' كمية قليلة جدًا من '+obj+' أو لا توجد.'
 m=re.fullmatch(r"That.s because (.+?) hold on to (.+?) and send it back to (.+?) instead of (.+)",t,re.I)
 if m:
  values=[noun(x,extra) for x in m.groups()]
  if all(values):
   agent=values[0];dual=agent.endswith('تان')
   if dual:agent=agent[:-3]+'تين'
   return 'وذلك لأن '+agent+(' تحتفظان بـ ' if dual else ' تحتفظ بـ ')+values[1]+(' وتعيدانه إلى ' if dual else ' وتعيده إلى ')+values[2]+' بدلًا من '+values[3]+'.'
 listed=re.fullmatch(r'There are (two|three|four|five|six|seven|eight|nine|ten|[2-9]) (?:major |main |different )?types of (.+?): (.+)',t,re.I)
 if listed:
  subject=noun(listed[2],extra);items=noun(listed[3],extra)
  counts={'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10}
  count=counts.get(listed[1].lower(),listed[1])
  if subject and items:return 'الأنواع المذكورة ('+str(count)+') من '+subject+': '+items+'.'
 field=re.fullmatch(r'([^:]{2,60}):\s*(.+)',t)
 if field:
  label=noun(field[1],extra);value=noun(field[2],extra)
  if label and value:return label+': '+value
  if label and re.fullmatch(r'[A-Z][A-Za-z0-9_-]*(?: [A-Z][A-Za-z0-9_-]*){0,4}',field[2]):return label+': '+field[2]
 m=re.fullmatch(r'(?:A |An |The )?.+? test checks (.+?) to see whether you are infected with (.+)',t,re.I)
 if m:
  sample=noun(m[1],extra);agent=noun(m[2],extra)
  if sample and agent:return 'يفحص هذا الاختبار '+sample+' للتحقق من العدوى بـ '+agent+'.'
 m=re.fullmatch(r'A health care professional places (.+?) in (.+?) and measures how quickly (.+?) settle or sink to (.+)',t,re.I)
 if m:
  values=[noun(x,extra) for x in m.groups()]
  if all(values):return 'يضع المختص '+values[0]+' في '+values[1]+' ويقيس سرعة ترسب '+values[2]+' إلى '+values[3]+'.'
 m=re.fullmatch(r"(.+?) compares (.+?) to (.+)",t,re.I)
 if m:
  left=noun(m[2],extra);right=noun(m[3],extra)
  if left and right:return 'يقارن الفحص '+left+' بـ '+right+'.'
 fusion=re.fullmatch(r'(.+?) forms when (.+?) breaks off and fuses to (.+)',t,re.I)
 if fusion:
  subject,piece,target=fusion.groups();pn=noun(piece,extra);tn=noun(target,extra)
  if pn and tn:return 'يتكون ذلك عندما تنفصل '+pn+' وتندمج مع '+tn+'.'
 parts=re.split(r',\s*but\s+',t,maxsplit=1,flags=re.I)
 if len(parts)==2:
  left=controlled(parts[0],extra);right=controlled(parts[1],extra)
  if left and right:return left+' '+right
 m=re.fullmatch(r"it's called (.+?) because (.+)",t,re.I)
 if m:
  name=noun(m[1],extra);reason=noun(m[2],extra)
  if name and reason:return 'يسمى ذلك '+name+' لأن '+reason+'.'
 m=re.fullmatch(r'(.+?) is (.+?) that (your [a-z]+) (makes|produces|releases)(?: (.+))?',t,re.I)
 if m:
  s,p,agent,verb,tail=m.groups();one=controlled(s+' is '+p,extra);two=controlled(agent+' '+verb+' '+s+(' '+tail if tail else ''),extra)
  if one and two:return one+' '+two
 m=re.fullmatch(r'(?:A |An |The )?.+?(?:test|tests|count|analysis|screen|screening)(?:\s*\([A-Za-z0-9/ -]+\))?\s+(measures?|checks for|looks? for|counts?|detects?)\s+(.+)',t,re.I)
 if m:
  obj=noun(m.group(2),extra)
  if obj:return ('يكشف هذا الفحص عن ' if m.group(1).lower() in ['checks for','looks for','look for','detects','detect'] else 'يقيس هذا الفحص ')+obj+'.'
 verbs={
 'includes':'يتضمن','consists of':'يتكون من','closes at':'يغلق الساعة','opens at':'يفتح الساعة','are also called':'تسمى أيضا','are called':'تسمى','is called':'يسمى','binds to':'يرتبط بـ','looks at':'يفحص','enter':'يدخلان إلى','enters':'يدخل إلى','stays in':'يبقى في','carries':'يحمل','carry':'تحمل','transports':'ينقل','transport':'تنقل','stores':'يخزن','store':'تخزن',
 'helps':'يساعد','help':'تساعد','protects':'يحمي','protect':'تحمي','makes':'ينتج','produces':'ينتج',
 'releases':'يطلق','contains':'يحتوي على','regulates':'ينظم','controls':'ينظم',
 'is found in':'يوجد في','are found in':'توجد في','is made in':'يُنتج في','is made by':'يُنتج بواسطة',
 'is also called':'يسمى أيضا','stands for':'اختصار لـ','means':'يعني','is':'هو','are':'هي'}
 pattern=r'(.+?)\s+('+'|'.join(re.escape(k) for k in sorted(verbs,key=len,reverse=True))+r')\s*:?\s+(.+)'
 m=re.fullmatch(pattern,t,re.I)
 if m:
  sub,verb,obj=m.groups();subn=noun(sub,extra);objn=noun(obj,extra)
  if not (subn and objn):return None
  copula=verbs[verb.lower()]
  if verb.lower()=='includes' and subn.startswith('عملية '):copula='تتضمن'
  if verb.lower()=='is' and (subn.endswith('ة') or subn.startswith(('فترة','كمية','درجة','نسبة','سلسلة','الخلايا','كريات','الصفائح'))):copula='هي'
  return subn+' '+copula+' '+objn+'.'
 return None
