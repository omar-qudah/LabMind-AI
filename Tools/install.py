import pathlib,urllib.request,json,zipfile,subprocess,os,hashlib,time
R=pathlib.Path(r'D:\LabMind')
os.environ.update(HF_HOME=str(R/'Cache/huggingface'),PIP_CACHE_DIR=str(R/'Cache/pip'),TEMP=str(R/'Temp'),TMP=str(R/'Temp'))
records=[]
def get(url,dest):
 dest=pathlib.Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():
  print("Downloading",url,flush=True)
  for attempt in range(4):
   try:
    req=urllib.request.Request(url,headers={'User-Agent':'LabMind educational setup'})
    with urllib.request.urlopen(req,timeout=120) as s,open(str(dest)+'.part','wb') as f:
     while data:=s.read(1024*1024):f.write(data)
    pathlib.Path(str(dest)+'.part').replace(dest);break
   except Exception:
    if attempt==3:raise
    time.sleep(3)
 h=hashlib.file_digest(open(dest,'rb'),'sha256').hexdigest()
 records.append({'url':url,'file':str(dest),'bytes':dest.stat().st_size,'sha256':h})
 print("Ready",dest.name,dest.stat().st_size,flush=True)
 return dest
z=get('https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip',R/'Cache/python.zip')
with zipfile.ZipFile(z) as f:f.extractall(R/'Python')
pth=R/'Python/python312._pth'
pth.write_text("python312.zip\n.\nLib/site-packages\nimport site\n")
pip=get('https://bootstrap.pypa.io/get-pip.py',R/'Tools/get-pip.py')
subprocess.run([str(R/'Python/python.exe'),str(pip),'--no-warn-script-location'],check=True)
packages=['onnxruntime==1.23.2','tokenizers==0.22.1','qdrant-client==1.16.1','pypdf==6.4.1','python-docx==1.2.0','openpyxl==3.1.5','beautifulsoup4==4.14.2','psutil==7.1.3','sentencepiece==0.2.1']
subprocess.run([str(R/'Python/python.exe'),'-m','pip','install','--only-binary=:all:','--no-warn-script-location',*packages],check=True)
z=get('https://github.com/ggml-org/llama.cpp/releases/download/b12948/llama-b12948-bin-win-cpu-x64.zip',R/'Cache/llama.zip')
with zipfile.ZipFile(z) as f:f.extractall(R/'Tools/llama')
get('https://huggingface.co/bartowski/Qwen_Qwen3-1.7B-GGUF/resolve/dcb19155b962dbb6389f4691a982043a8e651022/Qwen_Qwen3-1.7B-Q4_K_M.gguf',R/'Models/Qwen3-1.7B-Q4_K_M.gguf')
for name in ['onnx/model_quantized.onnx','tokenizer.json','tokenizer_config.json','config.json','README.md']:
 get('https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/'+name,R/'Models/e5'/name)
get('https://huggingface.co/intfloat/multilingual-e5-small/raw/main/README.md',R/'Models/e5/ORIGINAL-MODEL-CARD.md')
get('https://huggingface.co/Qwen/Qwen3-0.6B/raw/main/LICENSE',R/'Models/QWEN-LICENSE')
(R/'Logs/download-manifest.json').write_text(json.dumps(records,indent=2))

for rec in json.loads((R/'Project/model-provenance.json').read_text()):
 if rec.get('status')!='active':continue
 for f in rec['files']:
  target=R/'Models/Qwen3-1.7B-Q4_K_M.gguf' if f['file'].endswith('.gguf') else R/'Models/e5/onnx/model_quantized.onnx'
  if hashlib.file_digest(open(target,'rb'),'sha256').hexdigest()!=f['expectedSha256']:raise ValueError('Model checksum failed: '+str(target))
subprocess.run([str(R/'Python/python.exe'),'-m','pip','freeze'],stdout=open(R/'Project/requirements-lock.txt','w'),check=True)
subprocess.run([str(R/'Python/python.exe'),'-X','utf8',str(R/'Tools/download-translation.py')],check=True)
print("INSTALL COMPLETE",flush=True)

