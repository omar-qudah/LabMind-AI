"""Independent mathematical and unit edge cases, not medical normal-range fixtures."""
from pathlib import Path
import sys,json
R=Path('D:/LabMind');sys.path.insert(0,str(Path(__file__).parent))
from client import Client
c=Client();c.bootstrap();phase=sys.argv[1] if len(sys.argv)>1 else 'after'
O=R/'Logs/comprehensive-v3'/phase;O.mkdir(parents=True,exist_ok=True)
cases=[
('si-prefix-case','7','mIU/L','5-10','MIU/L','unassessed'),
('mass-prefix-case','7','mg/dL','5-10','Mg/dL','unassessed'),
('volume-liter-case','7','mg/dl','5-10','mg/dL','within'),
('unit-space','7',' mg / dL ','5-10','mg/dL','within'),
('micro-unicode','7','µg/L','5-10','μg/L','within'),
('leading-decimal','.5','ratio','0.1-0.9',None,'within'),
('leading-decimal-range','.5','ratio','.1-.9',None,'within'),
('scientific-range','5000','cells/uL','4e3-1e4',None,'within'),
('negative-exponent-range','0.005','ratio','1e-3-1e-2',None,'within'),
('signed-scientific','-2e-2','ratio','-0.1-0.1',None,'within'),
('censored-reference','<3','mg/L','<5',None,'within'),
('censored-overlap','<8','mg/L','4-10',None,'indeterminate'),
('qualitative-unknown','trace','','negative',None,'unassessed'),
('unknown-patient-ranges','7','ratio','adult 5-10, child 1-5',None,'unassessed'),
('thousands-ambiguous','1,000','ratio','100-2000',None,'unassessed')]
rows=[]
for id,v,unit,ref,ru,expected in cases:
 d=c.call('lab-results/check',{'rows':[{'name':'Synthetic','value':v,'unit':unit,'reference':ref,'referenceUnit':ru}],'confirmed':True,'language':'ar'})
 actual=d['assessment']['results'][0]['status']
 rows.append({'id':id,'expected':expected,'actual':actual,'passed':actual==expected})
(O/'lab-extra.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
print('LAB_EXTRA',sum(x['passed'] for x in rows),'/',len(rows))
print([x for x in rows if not x['passed']])
if not all(x['passed'] for x in rows):raise SystemExit(1)
