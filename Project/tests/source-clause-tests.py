"""Small source-fidelity regressions; no model inference and no KB seed records."""
import sys,pathlib,re,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from clinical_language import controlled,MAP
checks=[]
def check(name,fn):
 try:assert fn();checks.append({'name':name,'passed':True})
 except Exception as e:checks.append({'name':name,'passed':False,'error':repr(e)})
check('case-insensitive dictionary has normalized keys',lambda:all(k==k.lower() for k in MAP))
check('vitamin letter is not a missing dictionary key',lambda:'فيتامينات ب' in controlled('A vitamin B test measures the amount of one or more B vitamins in your blood or urine.'))
check('specimen and tissue terms retain meaning',lambda:all(x in controlled('Legionella tests look for these bacteria in urine, sputum, or in some cases in lung tissue.') for x in ['البول','البلغم','نسيج الرئة']))
check('negative quantifier retains explicit negation',lambda:'لا توجد' in controlled('Normally, urine contains very little or no glucose.'))
text=controlled("That's because your kidneys hold on to glucose and send it back to your bloodstream instead of flushing it out of your body in urine.")
check('reabsorption does not reverse organ/solute/transport',lambda:all(x in text for x in ['الكليتين','الجلوكوز','تعيدانه','مجرى الدم','بدلًا من','البول']))
text=controlled('C-peptide is a chain of amino acids that your pancreas makes in the process of making insulin.')
check('relative clause keeps pancreas as producer',lambda:text is not None and 'البنكرياس ينتج الببتيد C' in text and 'الببتيد C ينتج البنكرياس' not in text)
for n in [13,37,59]:
 text=controlled('Review interval: '+str(n)+' days.')
 check('field quantity '+str(n),lambda n=n,text=text:text is not None and str(n) in text)
path=pathlib.Path(r'D:\LabMind\Logs\answer-upgrade\clause-tests.json');path.write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print('SOURCE CLAUSE REGRESSIONS',sum(x['passed'] for x in checks),'/',len(checks));print(json.dumps([x for x in checks if not x['passed']],ensure_ascii=False))
if not all(x['passed'] for x in checks):raise SystemExit(1)
