import sys,pathlib,json,time,secrets,statistics
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');admin=Client();admin.bootstrap();c=Client()
name='speedqa_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
admin.call('auth/register',{'name':name,'password':pw,'fullName':'Source latency QA','email':name+'@example.invalid'});c.login(name,pw);u=c.call('auth/me');rows=[]
try:
 before=json.loads((R/'Project/tests/source-benchmark-questions.json').read_text(encoding='utf-8-sig'))
 for source in before:
  t=time.perf_counter();d=c.call('chat',{'question':source['question'],'language':source['language'],'mode':'kb','answerStyle':'evidence'})
  rows.append({'question':source['question'],'language':source['language'],'run':source['run'],'elapsedMs':(time.perf_counter()-t)*1000,'result':d})
  (R/'Logs/answer-upgrade/source-benchmark.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 def stats(xs):
  v=sorted(x['elapsedMs'] for x in xs);return {'n':len(v),'meanMs':statistics.mean(v),'medianMs':statistics.median(v),'p95Ms':v[max(0,__import__('math').ceil(len(v)*.95)-1)],'maxMs':max(v)}
 summary={'before':stats(before),'after':stats(rows),'firstPass':stats([x for x in rows if x['run']==1]),'repeated':stats([x for x in rows if x['run']==2])}
 (R/'Logs/answer-upgrade/speed-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
finally:admin.call('manage/users/'+str(u['id']),{'fullName':u['fullName'],'email':u['email'],'enabled':False,'role':'User'},'PUT')
