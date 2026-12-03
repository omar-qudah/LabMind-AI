import json,urllib.request,websocket,time,pathlib,base64,re
R=pathlib.Path(r'D:\LabMind');counter=0
target=json.load(urllib.request.urlopen('http://127.0.0.1:9224/json'))[0]
ws=websocket.create_connection(target['webSocketDebuggerUrl'],origin='http://localhost:9224',timeout=30)
events=[]
def cmd(method,params={}):
 global counter
 counter+=1;id=counter;ws.send(json.dumps({'id':id,'method':method,'params':params}))
 while True:
  msg=json.loads(ws.recv())
  if msg.get('id')==id:
   if 'error' in msg:raise RuntimeError(msg['error'])
   return msg.get('result',{})
  events.append(msg)
def js(expression):return cmd('Runtime.evaluate',{'expression':expression,'awaitPromise':True,'returnByValue':True}).get('result',{}).get('value')
cmd('Page.enable');cmd('Runtime.enable')
cmd('Emulation.setDeviceMetricsOverride',{'width':1440,'height':1000,'deviceScaleFactor':1,'mobile':False})
cmd('Page.navigate',{'url':'http://localhost:5103'});time.sleep(4)
password=re.search(r'Password: (.*)',(R/'admin-access.txt').read_text(encoding='utf-8-sig'))[1].strip()
result=js("fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json','X-LabMind':'1'},body:JSON.stringify({name:'admin',password:"+json.dumps(password)+"})}).then(r=>r.status)")
if result!=200:raise RuntimeError('Browser login failed')
cmd('Page.reload');time.sleep(5)
checks={'authenticated':js("!document.getElementById('shell').hidden"),'markdownLoaded':js("typeof marked.parse==='function'"),'sanitizerLoaded':js("typeof DOMPurify.sanitize==='function'"),'jqueryLoaded':js("typeof jQuery==='function'"),'noHorizontalOverflowDesktop':js('document.documentElement.scrollWidth<=innerWidth')}
for name in ['welcome','library','admin']:
 if name=='library':js("document.getElementById('documentsNav').click()");time.sleep(2)
 if name=='admin':js("document.getElementById('adminNav').click()");time.sleep(2)
 data=cmd('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})['data'];(R/'Project/docs/screenshots').mkdir(parents=True,exist_ok=True);(R/'Project/docs/screenshots'/f'{name}.png').write_bytes(base64.b64decode(data))
js("document.getElementById('chatNav').click()")
cmd('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':1,'mobile':True});time.sleep(2)
checks['noHorizontalOverflowMobile']=js('document.documentElement.scrollWidth<=innerWidth')
data=cmd('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})['data'];(R/'Project/docs/screenshots/mobile.png').write_bytes(base64.b64decode(data))
checks['javascriptExceptions']=[e for e in events if e.get('method')=='Runtime.exceptionThrown']
(R/'Logs/ui-results.json').write_text(json.dumps(checks,indent=2))
print(json.dumps(checks,indent=2))
ws.close()
