import pathlib,urllib.request,json,hashlib
R=pathlib.Path(r'D:\LabMind');repo='bartowski/Qwen_Qwen3-1.7B-GGUF'
info=json.load(urllib.request.urlopen('https://huggingface.co/api/models/'+repo+'?blobs=true',timeout=60))
base=json.load(urllib.request.urlopen('https://huggingface.co/api/models/Qwen/Qwen3-1.7B',timeout=60))
s=next(x for x in info['siblings'] if x['rfilename']=='Qwen_Qwen3-1.7B-Q4_K_M.gguf')
p=R/'Models/Qwen3-1.7B-Q4_K_M.gguf'
url='https://huggingface.co/'+repo+'/resolve/'+info['sha']+'/'+s['rfilename']
if not p.exists():
 with urllib.request.urlopen(url,timeout=180) as response,open(str(p)+'.part','wb') as f:
  while data:=response.read(1024*1024):f.write(data)
 pathlib.Path(str(p)+'.part').replace(p)
actual=hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
if actual!=s['lfs']['sha256']:raise ValueError('Model hash mismatch')
record={'repository':repo,'revision':info['sha'],'license':base.get('cardData',{}).get('license'),'baseModel':'Qwen/Qwen3-1.7B','status':'candidate','files':[{'file':s['rfilename'],'expectedSha256':s['lfs']['sha256'],'actualSha256':actual,'verified':True,'bytes':p.stat().st_size}],'reason':'Measured on-demand staging frees 2.6GB at idle; testing the requested 1.7B model after smaller models showed poor Arabic.'}
(R/'Logs/qwen17-provenance.json').write_text(json.dumps(record,indent=2));print('Verified 1.7B candidate',p.stat().st_size,'license',record['license'],flush=True)
