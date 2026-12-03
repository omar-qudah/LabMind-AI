import urllib.request,urllib.error,http.cookiejar,json,pathlib,getpass,re
R=pathlib.Path(r'D:\LabMind')
jar=http.cookiejar.CookieJar();client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def call(path,data):
 req=urllib.request.Request('http://localhost:5103/api/'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-LabMind':'1'})
 with client.open(req,timeout=120) as r:return json.load(r)
name=input('Administrator username [admin]: ').strip() or 'admin'
password=getpass.getpass('Password: ')
call('auth/login',{'name':name,'password':password})
print(json.dumps(call('documents/import',{}),indent=2))
print('Indexing runs in the background. View status in the document library.')
