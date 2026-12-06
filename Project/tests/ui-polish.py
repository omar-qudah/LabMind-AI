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
 cmd('Emulation.setDeviceMetricsOverride',{'width':1365,'height':720,'deviceScaleFactor':1,'mobile':False})
 cmd('Page.navigate',{'url':'http://localhost:5103'});time.sleep(2)
 checks['checkboxInline']=js("(()=>{let a=document.querySelector('#rememberMe').getBoundingClientRect(),b=document.querySelector('.remember-row span').getBoundingClientRect();return a.width===16&&Math.abs((a.y+a.height/2)-(b.y+b.height/2))<2&&b.x>a.right})()")
 checks['authButtonsStyled']=js("getComputedStyle(document.querySelector('#signUp')).backgroundColor==='rgba(0, 0, 0, 0)'&&document.querySelector('.login-actions')!==null")
 js("document.querySelector('#signUp').click()")
 checks['registerDialogWorks']=js("document.querySelector('#dialog').open&&document.querySelector('#dialogTitle').textContent.includes('Create')")
 js("document.querySelector('#closeDialog').click();document.querySelector('#forgotPassword').click()")
 checks['forgotPasswordWorks']=wait("!document.querySelector('#toast').hidden",10)
 js("document.querySelector('#toast').hidden=true")
 (folder/'signin-desktop.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 for width in [390,320]:
  cmd('Emulation.setDeviceMetricsOverride',{'width':width,'height':740,'deviceScaleFactor':1,'mobile':True});time.sleep(.4)
  checks['signinNoOverflow'+str(width)]=js('document.documentElement.scrollWidth<=innerWidth')
  checks['buttonsInsideCard'+str(width)]=js("(()=>{let a=document.querySelector('.login-card').getBoundingClientRect();return [...document.querySelectorAll('.login-actions button')].every(b=>{let r=b.getBoundingClientRect();return r.left>=a.left&&r.right<=a.right&&r.height>=40})})()")
 (folder/'signin-mobile.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 cmd('Emulation.setDeviceMetricsOverride',{'width':1365,'height':720,'deviceScaleFactor':1,'mobile':False})
 pw=re.search(r'Password: (.*)',(R/'admin-access.txt').read_text(encoding='utf-8-sig'))[1].strip()
 js("document.querySelector('#username').value='admin';document.querySelector('#password').value="+json.dumps(pw)+";document.querySelector('#loginForm').requestSubmit()")
 checks['loginWorks']=wait("!document.querySelector('#shell').hidden")
 js("document.body.classList.add('dark');document.querySelector('#sessions').style.visibility='hidden'")
 checks['thinScrollbar']=js("getComputedStyle(document.querySelector('#chatScroll')).scrollbarWidth==='thin'&&getComputedStyle(document.querySelector('#sessions')).scrollbarWidth==='thin'")

 for width,height in [(1365,606),(1365,720),(1092,485),(1440,900)]:
  cmd('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False});time.sleep(.3)
  checks['recentVisible'+str(width)+'x'+str(height)]=js("(()=>{let r=document.querySelector('#sessions').getBoundingClientRect();return r.height>=100&&r.top>=0&&r.bottom<=innerHeight})()")
 cmd('Emulation.setDeviceMetricsOverride',{'width':1365,'height':606,'deviceScaleFactor':1,'mobile':False})
 js("document.querySelector('#sessions').style.visibility='visible';document.querySelector('#historySearch').value='UNMATCHED-SEARCH-XYZ';document.querySelector('#historySearch').dispatchEvent(new Event('input'))")
 checks['conversationSearchWorks']=js("document.querySelector('#sessions').textContent==='No matching conversations'")
 js("document.querySelector('#historySearch').value='';document.querySelector('#historySearch').dispatchEvent(new Event('input'));document.querySelector('#sessions').style.visibility='hidden'")
 checks['chatNoOverflow']=js('document.documentElement.scrollWidth<=innerWidth')
 checks['accountAndSignoutVisible']=js("(()=>{let r=document.querySelector('#logout').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight})()")
 (folder/'chat-dark.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 cmd('Emulation.setDeviceMetricsOverride',{'width':390,'height':740,'deviceScaleFactor':1,'mobile':True});time.sleep(.4)
 js("document.querySelector('#menuToggle').click()")
 checks['mobileSidebarVisible']=js("document.querySelector('.sidebar').classList.contains('open')")
 checks['mobileSignoutVisible']=js("document.querySelector('#logout').getBoundingClientRect().bottom<=innerHeight")

 js("document.querySelector('.sidebar').classList.remove('open');document.querySelector('#question').value='ما هو فحص CBC؟';document.querySelector('#askForm').requestSubmit()")
 checks['answerForActions']=wait("document.querySelectorAll('.message.assistant .answer').length===1&&!state.busy",20)
 js("window.__copiedAnswer='';Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{window.__copiedAnswer=text;}}});[...document.querySelectorAll('.message-tools button')].find(b=>b.textContent==='Copy').click()")
 checks['copyHandlerUsesActualAnswer']=js("window.__copiedAnswer.includes('يقيس هذا الفحص')")
 js("[...document.querySelectorAll('.message-tools button')].find(b=>b.textContent==='Regenerate').click()")
 checks['regenerateCompletes']=wait("document.querySelectorAll('.message.assistant .answer').length===2&&!state.busy",20)
 js("window.__qaXss=0;message('assistant','<img src=x onerror=window.__qaXss=1><script>window.__qaXss=2</script>')")
 time.sleep(.4)
 checks['renderedHtmlSanitized']=js("window.__qaXss===0&&document.querySelector('.messages').querySelectorAll('[onerror],script').length===0")
 checks['arabicAnswerRtl']=js("document.querySelector('.message.assistant').dir==='rtl'")
 checks['javascriptExceptions']=[e.get('params',{}).get('exceptionDetails',{}).get('text','Exception') for e in events if e.get('method')=='Runtime.exceptionThrown']

finally:
 if ws:ws.close()
 p.terminate()
 try:p.wait(10)
 except subprocess.TimeoutExpired:p.kill()
 (R/'Logs/ui-polish.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
 print(json.dumps(checks,indent=2))
