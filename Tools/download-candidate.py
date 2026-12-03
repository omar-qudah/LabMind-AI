"""One justified replacement after the 0.6B model failed independent Arabic checks.
The replacement has fewer KV heads (2 versus 8), reducing context-memory requirements."""
import pathlib,urllib.request,json,hashlib,time
R=pathlib.Path(r'D:\LabMind');repo='Qwen/Qwen2.5-1.5B-Instruct-GGUF'
info=json.load(urllib.request.urlopen('https://huggingface.co/api/models/'+repo+'?blobs=true',timeout=60))
s=next(x for x in info['siblings'] if x['rfilename']=='qwen2.5-1.5b-instruct-q4_k_m.gguf')
p=R/'Models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf';url='https://huggingface.co/'+repo+'/resolve/'+info['sha']+'/'+s['rfilename']
if not p.exists():
 print('Downloading verified 1.5B candidate to D',flush=True)
 with urllib.request.urlopen(url,timeout=180) as response,open(str(p)+'.part','wb') as f:
  while data:=response.read(1024*1024):f.write(data)
 pathlib.Path(str(p)+'.part').replace(p)
actual=hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
if actual!=s['lfs']['sha256']:raise ValueError('Model checksum mismatch')
record={'repository':repo,'revision':info['sha'],'license':info.get('cardData',{}).get('license'),'files':[{'file':s['rfilename'],'expectedSha256':s['lfs']['sha256'],'actualSha256':actual,'verified':True,'bytes':p.stat().st_size}],'reason':'Prior 0.6B model failed factual Arabic checks; 1.5B instruct model has 2 KV heads for lower cache memory.'}
(R/'Logs/replacement-model-provenance.json').write_text(json.dumps(record,indent=2))
print('Candidate download and upstream SHA256 verification complete',p.stat().st_size,flush=True)
