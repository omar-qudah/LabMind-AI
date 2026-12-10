import os,sys,pathlib,json,time,subprocess,urllib.request,base64,re
os.environ['TEMP']=r'D:\LabMind\Temp';os.environ['TMP']=r'D:\LabMind\Temp'
import websocket
R=pathlib.Path(r'D:\LabMind');browser=next((p for p in [pathlib.Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'),pathlib.Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')] if p.exists()),None)
if not browser:raise RuntimeError('No installed browser found')
p=subprocess.Popen([str(browser),'--headless','--disable-gpu','--no-first-run','--disable-background-networking','--remote-debugging-port=9225','--remote-allow-origins=http://localhost:9225',r'--user-data-dir=D:\LabMind\Cache\browser-upgrade',r'--disk-cache-dir=D:\LabMind\Cache\browser-upgrade-cache','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000)
ws=None;checks={};events=[];counter=0
try:
 for _ in range(40):
  try:target=json.load(urllib.request.urlopen('http://127.0.0.1:9225/json'))[0];break
  except Exception:time.sleep(.25)
 ws=websocket.create_connection(target['webSocketDebuggerUrl'],origin='http://localhost:9225',timeout=30)
 def cmd(method,params={}):
  global counter
  counter+=1;id=counter;ws.send(json.dumps({'id':id,'method':method,'params':params}))
  while True:
   m=json.loads(ws.recv())
   if m.get('id')==id:
    if 'error' in m:raise RuntimeError(m['error'])
    return m.get('result',{})
   events.append(m)
 def js(s):return cmd('Runtime.evaluate',{'expression':s,'awaitPromise':True,'returnByValue':True}).get('result',{}).get('value')
 def wait(s,seconds=15):
  for _ in range(seconds*4):
   if js(s):return True
   time.sleep(.25)
  return False
 cmd('Page.enable');cmd('Runtime.enable')
 cmd('Emulation.setDeviceMetricsOverride',{'width':1440,'height':1000,'deviceScaleFactor':1,'mobile':False});cmd('Page.navigate',{'url':'http://localhost:5103'});time.sleep(2)
 pw=re.search(r'Password: (.*)',(R/'admin-access.txt').read_text(encoding='utf-8-sig'))[1].strip()
 js("document.getElementById('username').value='admin';document.getElementById('password').value="+json.dumps(pw)+";document.getElementById('loginForm').requestSubmit();")
 checks['signInFormWorks']=wait("document.getElementById('shell')&&!document.getElementById('shell').hidden")
 checks['modelAnswerDefault']=js("document.getElementById('answerStyle').value==='generated'")
 js("document.getElementById('question').value='ما هو فحص CBC؟';document.getElementById('askForm').requestSubmit();")
 checks['modelAnswerRendered']=wait("document.querySelector('.message.assistant .answer')?.textContent.includes('كريات الدم الحمراء')",40)
 checks['citationsRendered']=wait("document.querySelectorAll('.message.assistant details.source').length>0",30)
 checks['chatDesktopNoOverflow']=js('document.documentElement.scrollWidth<=innerWidth')
 folder=R/'Logs/generation-labs/admin-ui';folder.mkdir(parents=True,exist_ok=True)
 js("document.getElementById('sessions').style.visibility='hidden'")
 (folder/'chat.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 cmd('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':1,'mobile':True});time.sleep(1)
 checks['chatMobileNoOverflow']=js('document.documentElement.scrollWidth<=innerWidth')
 cmd('Emulation.setDeviceMetricsOverride',{'width':1440,'height':1000,'deviceScaleFactor':1,'mobile':False})
 cmd('Page.navigate',{'url':'http://localhost:5103/admin.html'});checks['adminChartsLoaded']=wait("document.querySelectorAll('canvas').length>=4",20)
 checks['adminNoError']=js("document.getElementById('error').textContent===''")
 (folder/'overview.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 for label,probe in [('Users',"document.querySelector('table')?.textContent.includes('username')"),('RAG Settings',"document.querySelector('[data-setting=keywordWeight]')!==null"),('Knowledge Base',"document.querySelector('table')?.textContent.includes('vectors')"),('System Monitoring',"document.getElementById('content').textContent.includes('Qwen3')")]:
  js("Array.from(document.querySelectorAll('#adminMenu button')).find(b=>b.textContent==="+json.dumps(label)+").click()")
  checks[label+'Page']=wait(probe,20)
 cmd('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':1,'mobile':True});time.sleep(1)
 checks['adminMobileNoOverflow']=js('document.documentElement.scrollWidth<=innerWidth')
 cmd('Emulation.setDeviceMetricsOverride',{'width':1440,'height':1000,'deviceScaleFactor':1,'mobile':False})
 js("Array.from(document.querySelectorAll('#adminMenu button')).find(b=>b.textContent==='Roles and Permissions').click()")
 checks['rolesUseCards']=wait("document.querySelectorAll('.role-card').length===2",15)
 checks['rolesNoRawJson']=js("document.getElementById('content').querySelectorAll('pre').length===0")
 (folder/'roles.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 cmd('Network.enable');cmd('Network.emulateNetworkConditions',{'offline':False,'latency':250,'downloadThroughput':2000000,'uploadThroughput':2000000})
 js("Array.from(document.querySelectorAll('#adminMenu button')).find(b=>b.textContent==='Overview').click();Array.from(document.querySelectorAll('#adminMenu button')).find(b=>b.textContent==='Roles and Permissions').click()")
 time.sleep(3)
 checks['rapidNavigationNoStaleOverview']=js("document.getElementById('title').textContent==='Roles and Permissions'&&document.getElementById('content').querySelectorAll('.role-card').length===2&&document.getElementById('content').querySelectorAll('.metric,canvas').length===0")
 cmd('Network.emulateNetworkConditions',{'offline':False,'latency':0,'downloadThroughput':-1,'uploadThroughput':-1})
 js("Array.from(document.querySelectorAll('#adminMenu button')).find(b=>b.textContent==='RAG Settings').click()")
 checks['settingsUseLabeledForm']=wait("document.querySelectorAll('.setting-field').length>=15",15)
 checks['weightsShowPercentages']=js("document.querySelector('[data-setting=keywordWeight]').value==='50'&&document.querySelector('[data-setting=semanticWeight]').value==='50'")
 (folder/'settings.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 checks['javascriptExceptions']=[e.get('params',{}).get('exceptionDetails',{}).get('text','Exception') for e in events if e.get('method')=='Runtime.exceptionThrown']
finally:
 if ws:ws.close()
 p.terminate()
 try:p.wait(10)
 except subprocess.TimeoutExpired:p.kill()
 (R/'Logs/ui-upgrade.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
 print(json.dumps(checks,indent=2))
