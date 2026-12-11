"""Private laboratory preview only: preserve column alignment, never change chat indexing."""
import sys,pathlib,json
from pypdf import PdfReader
p=pathlib.Path(sys.argv[1]).resolve()
root=pathlib.Path("D:/LabMind").resolve()
if not any(p.is_relative_to(root/x) for x in ["Documents","Uploads"]):raise ValueError("Invalid report path")
if not p.is_file() or p.stat().st_size>30*1024*1024:raise ValueError("Invalid report size")
reader=PdfReader(str(p))
if len(reader.pages)>100:raise ValueError("Split reports longer than 100 pages")
text="\n".join(page.extract_text(extraction_mode="layout") or "" for page in reader.pages)
if not text.strip():raise ValueError("This scan needs a readable text layer; no results were inferred.")
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"text":text},ensure_ascii=False))
