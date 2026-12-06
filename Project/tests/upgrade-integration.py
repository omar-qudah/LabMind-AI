import sys,json,time,secrets,urllib.error,pathlib
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=pathlib.Path(r'D:\LabMind');checks=[];admin=Client();admin.bootstrap()
def check(name,test):
 try:
  result=test();assert result is not False;checks.append({'name':name,'passed':True})
 except Exception as e:checks.append({'name':name,'passed':False,'error':str(e)})
 (R/'Logs/upgrade-integration.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
def denied(client,path,data=None,method=None,status=(401,403,404)):
 try:client.call(path,data,method);return False
 except urllib.error.HTTPError as e:return e.code in status
check('anonymous admin denied',lambda:denied(Client(),'manage/users'))
name='qa_'+secrets.token_hex(4);password=secrets.token_urlsafe(20)+'aA1'
a=Client();b=Client()
for client,suffix in [(a,'a'),(b,'b')]:
 check('registration '+suffix,lambda client=client,suffix=suffix:client.call('auth/register',{'name':name+suffix,'password':password,'fullName':'QA temporary account','email':name+suffix+'@example.invalid','role':'Admin'}))
 check('user login '+suffix,lambda client=client,suffix=suffix:client.login(name+suffix,password))
check('registration cannot assign Admin',lambda:a.call('auth/me')['role']=='User')
uid=a.call('auth/me')['id'];bid=b.call('auth/me')['id']
check('regular user admin denied',lambda:denied(a,'manage/users'))
check('regular user debug denied',lambda:denied(a,'manage/retrieval-test',{'question':'test','mode':'hybrid'}))
check('regular user settings denied',lambda:denied(a,'manage/settings',{},'PUT'))
check('profile save',lambda:a.call('auth/profile',{'fullName':'QA profile','email':name+'a@example.invalid'},'PUT'))
check('profile read',lambda:a.call('auth/me')['fullName']=='QA profile')
check('last administrator protected',lambda:denied(admin,'manage/users/1',{'fullName':'','email':'','enabled':False,'role':'User'},'PUT',(400,)))
check('user search filtering pagination',lambda:len(admin.call('manage/users?search='+name+'&role=User&status=active&page=1&size=1')['items'])==1)
for days in [1,7,30,90]:
 import datetime
 now=datetime.datetime.now(datetime.timezone.utc).date();start=now-datetime.timedelta(days=days-1)
 check('dashboard date range '+str(days),lambda start=start:admin.call('manage/analytics?start='+str(start)+'&end='+str(now)))
check('dashboard invalid range rejected',lambda:denied(admin,'manage/analytics?start=2020-01-01&end=2026-12-06',status=(400,)))
config=admin.call('manage/settings')
check('default equal hybrid weights',lambda:config['mode']=='hybrid' and config['keywordWeight']==.5 and config['semanticWeight']==.5)
bad=dict(config,keywordWeight=.9,semanticWeight=.9)
check('weights must sum to one',lambda:denied(admin,'manage/settings',bad,'PUT',(400,)))
check('settings persisted',lambda:admin.call('manage/settings',config,'PUT'))
check('monitor actual values',lambda:admin.call('manage/monitor')['sql'])
check('roles endpoint',lambda:len(admin.call('manage/roles')['roles'])==2)
check('admin suspend',lambda:admin.call('manage/users/'+str(uid),{'fullName':'QA','email':name+'a@example.invalid','role':'User','enabled':False},'PUT'))
check('suspension revokes cookie',lambda:denied(a,'auth/me'))
check('suspended login denied',lambda:denied(a,'auth/login',{'name':name+'a','password':password},status=(401,)))
check('admin reactivate',lambda:admin.call('manage/users/'+str(uid),{'fullName':'QA','email':name+'a@example.invalid','role':'User','enabled':True},'PUT'))
a.login(name+'a',password)
check('admin role change',lambda:admin.call('manage/users/'+str(uid),{'fullName':'QA','email':name+'a@example.invalid','role':'Admin','enabled':True},'PUT'))
check('role change revokes old session',lambda:denied(a,'auth/me'))
admin.call('manage/users/'+str(uid),{'fullName':'QA','email':name+'a@example.invalid','role':'User','enabled':True},'PUT');a.login(name+'a',password)
reset=admin.call('manage/users/'+str(uid)+'/reset',{})
newpass=secrets.token_urlsafe(20)+'aA1'
check('secure password reset',lambda:a.call('auth/reset-password',{'name':name+'a','token':reset['token'],'newPassword':newpass}))
check('reset revokes sessions',lambda:denied(a,'auth/me'))
check('reset token single use',lambda:denied(a,'auth/reset-password',{'name':name+'a','token':reset['token'],'newPassword':password},status=(400,)))
a.login(name+'a',newpass)
sessions=a.call('auth/sessions');sid=next(x['id'] for x in sessions if x['current'])
check('own session revoke',lambda:a.call('auth/sessions/'+sid,method='DELETE'))
check('revoked session denied',lambda:denied(a,'auth/me'))
a.login(name+'a',newpass)
marker='QA_PRIVATE_'+secrets.token_hex(8)
did=a.upload('qa-private.txt','Synthetic nonclinical test fixture. The ZX-47 training instrument uses the inventory code '+marker+'. This is a fictional device, not a medical procedure.')[0]['id'];a.wait_doc(did)
bdid=b.upload('qa-other.txt','Synthetic nonclinical test fixture. Device OTHER-84 uses code HIDDEN-662.')[0]['id'];b.wait_doc(bdid)
check('other user document hidden',lambda:not any(d['id']==did for d in b.call('documents')))
check('other user preview denied',lambda:denied(b,'documents/'+str(did)+'/content'))
check('other user delete denied',lambda:denied(b,'documents/'+str(did),method='DELETE'))
check('other user reindex denied',lambda:denied(b,'documents/'+str(did)+'/reindex',{}))
check('admin debug excludes private documents',lambda:marker not in json.dumps(admin.call('manage/retrieval-test',{'question':marker,'mode':'hybrid'})))
check('admin library excludes private documents',lambda:not any(x['id']==did for x in admin.call('manage/documents')))
check('feedback review redacted',lambda:all('question' not in x for x in admin.call('manage/feedback')['unanswered']))
check('audit created',lambda:any(x['action']=='Password reset link issued' for x in admin.call('manage/audit')))
# Store temporary fixture identity privately for independent generation test; never tracked.
(R/'Logs/qa-fixture.json').write_text(json.dumps({'name':name+'a','password':newpass,'otherName':name+'b','otherPassword':password,'id':uid,'otherId':bid,'documentId':did,'otherDocumentId':bdid,'marker':marker}),encoding='utf-8')
print('CHECKS',len(checks),'PASSED',sum(x['passed'] for x in checks),'FAILED',[x for x in checks if not x['passed']],flush=True)
