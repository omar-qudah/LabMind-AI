import urllib.request,urllib.error,http.cookiejar,json,pathlib,re,time,secrets
R=pathlib.Path(r'D:\LabMind')
class Client:
 def __init__(self):self.jar=http.cookiejar.CookieJar();self.http=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
 def call(self,path,data=None,method=None):
  req=urllib.request.Request('http://localhost:5103/api/'+path,data=json.dumps(data).encode() if data is not None else None,method=method,headers={'Content-Type':'application/json','X-LabMind':'1'})
  with self.http.open(req,timeout=300) as r:
   b=r.read();return json.loads(b) if b else {}
 def login(self,name,password):return self.call('auth/login',{'name':name,'password':password})
 def bootstrap(self):
  text=(R/'admin-access.txt').read_text(encoding='utf-8-sig')
  return self.login('admin',re.search(r'Password: (.*)',text)[1].strip())
 def upload(self,name,text,kb=False):
  boundary='LabMind'+secrets.token_hex(12)
  body=('--'+boundary+'\r\nContent-Disposition: form-data; name="files"; filename="'+name+'"\r\nContent-Type: text/plain\r\n\r\n'+text+'\r\n--'+boundary+'--\r\n').encode()
  req=urllib.request.Request('http://localhost:5103/api/documents/upload',data=body,headers={'Content-Type':'multipart/form-data; boundary='+boundary,'X-LabMind':'1'})
  with self.http.open(req,timeout=300) as r:return json.load(r)
 def wait_doc(self,id):
  for _ in range(180):
   d=next(x for x in self.call('documents') if x['id']==id)
   if d['status']=='Ready':return d
   if d['status']=='Failed':raise RuntimeError(d['error'])
   time.sleep(2)
  raise TimeoutError('Indexing')
