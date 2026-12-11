import os,sys,pathlib,json,time,subprocess,urllib.request,base64,re
os.environ['TEMP']=r'D:\LabMind\Temp';os.environ['TMP']=r'D:\LabMind\Temp'
import websocket
R=pathlib.Path(r'D:\LabMind');browser=next((p for p in [pathlib.Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'),pathlib.Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')] if p.exists()),None)
if not browser:raise RuntimeError('No installed browser found')
p=subprocess.Popen([str(browser),'--headless','--disable-gpu','--no-first-run','--disable-background-networking','--remote-debugging-port=9225','--remote-allow-origins=http://localhost:9225',r'--user-data-dir=D:\LabMind\Cache\browser-upgrade',r'--disk-cache-dir=D:\LabMind\Cache\browser-upgrade-cache','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000)
ws=None;checks={};events=[];counter=0;owner=None;admin=None;created=None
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

 sys.path.insert(0,str(R/'Project/tests'))
 from client import Client
 import secrets
 admin=Client();admin.bootstrap();owner=Client();name='labui_'+secrets.token_hex(4);pw=secrets.token_urlsafe(20)+'Aa1'
 admin.call('auth/register',{'name':name,'password':pw,'fullName':'Synthetic lab UI','email':name+'@example.invalid'});owner.login(name,pw);created=owner.call('auth/me')
 folder=R/'Logs/generation-labs/ui';folder.mkdir(parents=True,exist_ok=True)
 cmd('Emulation.setDeviceMetricsOverride',{'width':1365,'height':720,'deviceScaleFactor':1,'mobile':False})
 cmd('Page.navigate',{'url':'http://localhost:5103'});time.sleep(2)
 js("fetch('/api/auth/logout',{method:'POST',headers:{'X-LabMind':'1'}})")
 cmd('Page.navigate',{'url':'http://localhost:5103'});time.sleep(1)
 js("document.querySelector('#username').value="+json.dumps(name)+";document.querySelector('#password').value="+json.dumps(pw)+";document.querySelector('#loginForm').requestSubmit()")
 checks['userLogin']=wait("!document.querySelector('#shell').hidden")
 checks['generatedDefault']=js("document.querySelector('#answerStyle').value==='generated'")
 js("document.querySelector('#labNav').click()")
 checks['labViewVisible']=wait("!document.querySelector('#labView').hidden")
 checks['arabicDefaultRtl']=js("document.querySelector('#labLanguage').value==='ar'&&document.querySelector('#labView').dir==='rtl'")
 js("document.querySelector('#labDemo').click()")
 checks['demoNotPreconfirmed']=js("!document.querySelector('#labConfirmed').checked")
 js("document.querySelector('#labAnalyze').click()")
 checks['unconfirmedRequiresReview']=wait("document.querySelectorAll('#labOutput .lab-result-table .lab-badge.unassessed').length===2&&!document.querySelector('#labAnalyze').disabled",15)
 fixture=R/'Temp/lab-ui-report.csv';fixture.write_text('Test,Result,Unit,Reference\nHb,9.8,g/dL,12-16\nMCV,72,fL,80-100',encoding='utf-8')
 root=cmd('DOM.getDocument')['root']['nodeId'];fileid=cmd('DOM.querySelector',{'nodeId':root,'selector':'#labFile'})['nodeId']
 cmd('DOM.setFileInputFiles',{'nodeId':fileid,'files':[str(fixture)]})
 checks['realPrivateReportUpload']=wait("document.querySelector('#labDocument').value!==''&&document.querySelectorAll('#labRows tr').length===2",120)
 checks['parsedValues']=js("[...document.querySelectorAll('#labRows input[data-key=value]')].map(x=>x.value).join(',')==='9.8,72'")
 checks['parsedReferences']=js("[...document.querySelectorAll('#labRows input[data-key=reference]')].map(x=>x.value).join(',')==='12-16,80-100'")
 checks['parsedRequiresConfirmation']=js("!document.querySelector('#labConfirmed').checked")
 js("document.querySelector('#labAge').value='35';document.querySelector('#labPregnant').value='false';document.querySelector('#labSuggest').checked=true;document.querySelector('#labConfirmed').checked=true;document.querySelector('#labAnalyze').click()")
 checks['checkedTableBeforeNarration']=wait("document.querySelectorAll('#labOutput .lab-result-table .lab-badge.low').length===2",10)
 checks['relationAndFollowup']=js("document.querySelector('#labOutput').textContent.includes('الفيريتين')")
 checks['actualModelNarration']=wait("!document.querySelector('#labAnalyze').disabled&&document.querySelector('#labOutput .answer').textContent.includes('الهيموغلوبين')&&!document.querySelector('#labOutput .answer').textContent.includes('لم يعتمد')",120)
 checks['referencesLinked']=js("document.querySelectorAll('#labOutput a[href^=\"https://\"]').length>=2")
 js("document.querySelector('#labOutput').scrollIntoView({block:'start'})");time.sleep(.3)
 (folder/'analysis-ar.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 checks['perTestCardsVisible']=js("document.querySelectorAll('#labOutput .lab-detail').length===2")
 checks['labInputsStyled']=js("parseFloat(getComputedStyle(document.querySelector('#labRows input')).borderRadius)>=8")
 checks['summaryVisible']=js("document.querySelector('#labOutput .lab-summary-grid')!==null")
 for width in [390,1365]:
  cmd('Emulation.setDeviceMetricsOverride',{'width':width,'height':740,'deviceScaleFactor':1,'mobile':width<500});time.sleep(.2)
  (folder/('analysis-'+str(width)+'.png')).write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
  checks['noRootOverflow'+str(width)]=js('document.documentElement.scrollWidth<=innerWidth')
 cmd('Emulation.setDeviceMetricsOverride',{'width':1365,'height':606,'deviceScaleFactor':1,'mobile':False})
 checks['sidebarSignoutVisible']=js("document.querySelector('#logout').getBoundingClientRect().bottom<=innerHeight")
 checks['bidiNumericIsolation']=js("document.querySelector('#labOutput .answer bdi[dir=ltr]')!==null")
 js("(()=>{let field=document.querySelector('#labRows input[data-key=value]');field.value='10.2';field.dispatchEvent(new Event('input',{bubbles:true}));})()")
 checks['editingInvalidatesPreviousAnalysis']=js("document.querySelector('#labOutput').hidden&&!document.querySelector('#labConfirmed').checked")
 js("document.querySelector('#logout').click()")
 checks['logoutClearsReport']=wait("document.querySelector('#login').hidden===false&&document.querySelector('#labOutput').hidden&&document.querySelector('#labRows input[data-key=name]').value===''",10)
 checks['javascriptExceptions']=[e.get('params',{}).get('exceptionDetails',{}).get('text','Exception') for e in events if e.get('method')=='Runtime.exceptionThrown']
 fixture.unlink(missing_ok=True)

finally:
 if owner:
  try:
   for d in owner.call('documents'):
    if not d['isKnowledgeBase']:owner.call('documents/'+str(d['id']),method='DELETE')
  except Exception:pass
 if created and admin:
  try:admin.call('manage/users/'+str(created['id']),{'fullName':created['fullName'],'email':created['email'],'enabled':False,'role':'User'},'PUT')
  except Exception:pass
 if ws:ws.close()
 p.terminate()
 try:p.wait(10)
 except subprocess.TimeoutExpired:p.kill()
 (R/'Logs/generation-labs/ui-checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
 print(json.dumps(checks,indent=2))

assert not checks.get('javascriptExceptions') and all(v for v in checks.values() if isinstance(v,bool)), 'UI checks failed'
