import sys,json,urllib.request
from pathlib import Path
sys.path.insert(0,r'D:\LabMind\Project\tests')
from client import Client
R=Path(r'D:\LabMind');c=Client();c.bootstrap();docs=c.call('manage/documents');m=c.call('manage/monitor');settings=c.call('manage/settings')
before=json.loads((R/'Logs/answer-upgrade/before/before-documents.json').read_text(encoding='utf-8-sig'))
expected={x['id'] for x in before if x['isKnowledgeBase']};actual={x['id'] for x in docs}
s={'health':json.load(urllib.request.urlopen('http://localhost:5103/api/health')),'activeReadyKnowledgeDocuments':sum(x['active'] and x['status']=='Ready' for x in docs),'knowledgeDocuments':len(docs),'vectorSumKnowledge':sum(x['vectors'] for x in docs),'totalVectors':m['service']['vectors'],'sameKnowledgeDocumentIds':expected==actual,'pending':m['pending'],'settings':settings}
(R/'Logs/answer-upgrade/final-snapshot.json').write_text(json.dumps(s,indent=2));print(json.dumps(s))
