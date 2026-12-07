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
 folder=R/'Logs/ui-polish';folder.mkdir(parents=True,exist_ok=True)

 folder=R/'Logs/answer-upgrade';folder.mkdir(parents=True,exist_ok=True)
 fixture=R/'Temp/ui-upload-proof.txt';fixture.write_text('Synthetic training record. Inventory code: UI-6842. Review interval: 29 days. Never use this fictional record for patient care.',encoding='utf-8')
 cmd('Emulation.setDeviceMetricsOverride',{'width':1365,'height':720,'deviceScaleFactor':1,'mobile':False})
 cmd('Page.navigate',{'url':'http://localhost:5103'});time.sleep(2)
 pw=re.search(r'Password: (.*)',(R/'admin-access.txt').read_text(encoding='utf-8-sig'))[1].strip()
 js("document.querySelector('#username').value='admin';document.querySelector('#password').value="+json.dumps(pw)+";document.querySelector('#loginForm').requestSubmit()")
 checks['login']=wait("!document.querySelector('#shell').hidden")
 js("document.querySelector('#mode').value='kb';document.querySelector('#attach').click()")
 root=cmd('DOM.getDocument')['root']['nodeId'];fileid=cmd('DOM.querySelector',{'nodeId':root,'selector':'#dialog input[type=file]'})['nodeId']
 cmd('DOM.setFileInputFiles',{'nodeId':fileid,'files':[str(fixture)]})
 checks['realUploadReady']=wait("[...document.querySelectorAll('#dialog button')].some(b=>b.textContent.includes('Ask about this file')&&!b.disabled)",160)
 checks['modeAutoUploads']=js("document.querySelector('#mode').value==='uploads'")
 checks['newDocumentSelected']=js("state.selected.length===1")
 did=js('state.selected[0]')
 js("[...document.querySelectorAll('#dialog button')].find(b=>b.textContent.includes('Ask about this file')).click()")
 checks['askButtonClosesDialog']=js("!document.querySelector('#dialog').open")
 checks['askButtonKeepsScope']=js("document.querySelector('#mode').value==='uploads'&&state.selected.length===1")
 js("document.querySelector('#question').value='What is the inventory code?';document.querySelector('#askForm').requestSubmit()")
 checks['answersActualUploadedFile']=wait("[...document.querySelectorAll('.message.assistant .answer')].some(e=>e.textContent.includes('UI-6842'))&&!state.busy",30)
 checks['javascriptExceptions']=[e.get('params',{}).get('exceptionDetails',{}).get('text','Exception') for e in events if e.get('method')=='Runtime.exceptionThrown']
 (folder/'upload-browser.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 if did:js("api('documents/"+str(did)+"','DELETE')")
 fixture.unlink(missing_ok=True)
finally:
 if ws:ws.close()
 p.terminate()
 try:p.wait(10)
 except subprocess.TimeoutExpired:p.kill()
 (R/'Logs/answer-upgrade/ui-upload.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
 print(json.dumps(checks,indent=2))
