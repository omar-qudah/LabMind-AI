"""Lab-only regressions. Synthetic test/reference values are not clinical defaults."""
import sys,pathlib,json,time,urllib.request
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client
c=Client();c.bootstrap();checks=[]
def check(name,ok):
 checks.append({"name":name,"passed":bool(ok)});print(name,bool(ok),flush=True)
def parse(t):return c.call("lab-results/preview",{"text":t})["preview"]["rows"]
def assess(rows,**kwargs):
 return c.call("lab-results/check",{"rows":rows,"confirmed":True,"language":"ar",**kwargs})["assessment"]
s="""Number of Tests : 4
Test Name                    Conventional Unit          SI Unit         Flag
Hb A1c (Glycosylated Hb), blood
level                        5.20 %
Normal Range: Normal         4.1 - 5.8
              Prediabetic    5.8 - 6.3
              Diabetic       >6.3
HDL Cholesterol, serum level 52.5 mg/dL                1.36 mmol/L
Normal Range: High Protective >56                       >1.45
              Low Protective 36 - 56                    0.93 - 1.45
              Poor Protective <36                       <0.93
Urea, serum level            24.2 mg/dL                 4.03 mmol/L
Normal Range:                11-49                     1.83-8.16
Creatinine, serum level      1.02 mg/dL                 90.2 umol/L
Normal Range:                0.6-1.4                   53.0-123.8
"""
rows=parse(s)
check("block-count",len(rows)==4)
check("wrapped-name",rows[0]["name"].startswith("Hb A1c"))
check("primary-units",[(r["value"],r["unit"]) for r in rows]==[("5.20","%"),("52.5","mg/dL"),("24.2","mg/dL"),("1.02","mg/dL")])
check("references", [r["reference"] for r in rows]==["4.1 - 5.8",">56","11-49","0.6-1.4"])
check("category-notes", "Low Protective" in rows[1]["referenceNotes"] and "Diabetic" in rows[0]["referenceNotes"])
a=assess(rows)
check("classification",[r["status"] for r in a["results"]]==["within","low","within","within"])
check("specific-analytes",[r["key"] for r in a["results"]]==["a1c","hdl","urea","creatinine"])
check("per-test-details",len(a["details"])==4 and all(x["url"].startswith("https://") for x in a["details"]))
check("kidney-limit","وحده لا يثبت" in a["details"][3]["text"])
check("hdl-target-not-diagnosis","وليست تشخيص" in a["details"][1]["text"])
for format in ["Test|Result|Unit|Reference\nGlucose|120|mg/dL|70-100","الفحص,النتيجة,الوحدة,المرجع\nHb,13,g/dL,12-16"]:
 check("delimited-"+str(len(checks)),len(parse(format))==1)
for t in ["Analyte Z 4.7 mg/L\nNormal Range: 2-8","Analyte Q 4.7 mg/L\nReference Range: 2-8"]:
 r=parse(t);check("alternate-heading-"+str(len(checks)),len(r)==1 and r[0]["reference"]=="2-8")
r=parse("Analyte Y 4.7 mg/L\nNormal Range: Male 2-8\nFemale 1-6")
check("demographic-not-auto-selected",len(r)==1 and r[0]["reference"]=="")
a=assess([{"name":"Unknown Z","value":"7","unit":"mg/L","reference":"5-10"}])
check("unknown-no-invention","غير موثق" in a["details"][0]["text"])
a=assess([{"name":"Hb","value":"12","unit":"g/L","reference":"12-16","referenceUnit":"g/dL"}])
check("unit-mismatch",a["results"][0]["status"]=="unassessed")
a=assess([{"name":"Hb","value":"12","unit":"g/L","reference":""}])
check("missing-range",a["results"][0]["status"]=="unassessed")
r=parse("Analyte Z 4.7 mg/L critical\nNormal Range: 2-8")
check("explicit-block-critical",len(r)==1 and r[0]["critical"])
out=pathlib.Path("D:/LabMind/Logs/lab-review");out.mkdir(exist_ok=True)
(out/"regression.json").write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding="utf8")
print("TOTAL",sum(x["passed"] for x in checks),len(checks),flush=True)
assert all(x["passed"] for x in checks)
