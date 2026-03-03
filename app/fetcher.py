"""
数据获取模块 - arXiv 和 CrossRef 免费 API
"""

import requests
import re
import zipfile
import io
from typing import Optional, Dict, Any


def fetch_arxiv_latex(arxiv_id: str) -> Optional[str]:
arxiv_id = arxiv_id.split('v')[0]
source_url = f"https://arxiv.org/e-print/{arxiv_id}"
try:
response = requests.get(source_url, timeout=30)
response.raise_for_status()
with zipfile.ZipFile(io.BytesIO(response.content)) as zip_ref:
tex_files = [f for f in zip_ref.namelist() if f.endswith('.tex')]
if not tex_files:
return None
for mf in ['main.tex', 'paper.tex', 'ms.tex']:
if mf in tex_files:
return zip_ref.read(mf).decode('utf-8', errors='ignore')
return zip_ref.read(tex_files[0]).decode('utf-8', errors='ignore')
except Exception as e:
print(f"获取 arXiv 源码失败：{e}")
return None


def fetch_crossref_doi(doi: str) -> Optional[Dict[str, Any]]:
url = f"https://api.crossref.org/works/{doi}"
headers = {"User-Agent": "PaperTranslator/1.0"}
try:
response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()
data = response.json()
if data["status"] != "ok":
return None
metadata = data["message"]
result = {
"doi": doi,
"title": metadata.get("title", [""])[0],
"arxiv_id": None
}
if "URL" in metadata:
match = re.search(r'arxiv\.org/abs/([0-9.]+)', metadata["URL"])
if match:
result["arxiv_id"] = match.group(1)
if doi.startswith("10.48550/"):
result["arxiv_id"] = doi.replace("10.48550/", "")
return result
except Exception as e:
print(f"查询 CrossRef 失败：{e}")
return None