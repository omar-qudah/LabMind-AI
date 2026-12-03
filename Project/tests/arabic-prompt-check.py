import pathlib,sys,json,urllib.request,time
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from client import Client,R
c=Client();c.bootstrap();docs=c.call('documents');cfg=json.loads((R/'private.settings.json').read_text())
cases=[('Hemoglobin A1C','شو بيقيس اختبار HbA1c؟'),('Complete Blood Count','كيف بتساعد خلايا الدم الحمراء الجسم؟'),('Liver Function','ليش بنحتاج فحوصات وظائف الكبد؟')]
results=[]
for fragment,question in cases:
 doc=next(d for d in docs if fragment.casefold() in d['title'].casefold());chunks=c.call('documents/'+str(doc['id'])+'/content')['chunks'];context=chunks[0]['text']
 system='أنت مساعد تعليمي للمختبرات. أجب باللغة العربية فقط من المقطع المقدم، بجملتين موجزتين. احتفظ بأسماء الفحوصات والمصطلحات الطبية بالإنجليزية إذا لزم الأمر، ولا تخترع معلومات أو تترجم المصطلحات ترجمة تخمينية. لا تشخص ولا تصف علاجا. أرجع JSON يحتوي answer للإجابة وsource برقم المقطع، أو صفر إن لم يكف الدليل. /no_think'
 schema={'type':'object','properties':{'answer':{'type':'string'},'source':{'type':'integer','enum':[0,1]}},'required':['answer','source'],'additionalProperties':False}
 body={'messages':[{'role':'system','content':system},{'role':'user','content':'[1] '+context+'\nالسؤال: '+question+'\nأجب بالعربية فقط. /no_think'}],'response_format':{'type':'json_schema','json_schema':{'name':'grounded_answer','strict':True,'schema':schema}},'max_tokens':220,'temperature':0,'chat_template_kwargs':{'enable_thinking':False}}
 req=urllib.request.Request('http://127.0.0.1:5114/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+cfg['LlmToken']})
 started=time.time();r=json.load(urllib.request.urlopen(req,timeout=300));results.append({'question':question,'response':r,'seconds':time.time()-started});(R/'Logs/arabic-prompt-check.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print(question,r['choices'][0]['message']['content'],flush=True)
