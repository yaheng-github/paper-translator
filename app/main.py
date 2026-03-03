"""
论文翻译工具 - 主应用
支持：PDF 上传、DOI 查询、arXiv 源码获取
输出：左右栏对比 HTML（原文/译文）
"""

from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from parser import LaTeXParser, PDFParser
from translator import Translator
from fetcher import fetch_arxiv_latex, fetch_crossref_doi

app = FastAPI(title="论文翻译工具", description="LaTeX 论文中英文翻译对比工具")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

translator = Translator()
latex_parser = LaTeXParser()
pdf_parser = PDFParser()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
return templates.TemplateResponse("index.html", {"request": request})


@app.post("/translate/pdf")
async def translate_pdf(file: UploadFile = File(...)):
temp_path = f"/tmp/{file.filename}"
with open(temp_path, "wb") as f:
f.write(await file.read())

text_content = pdf_parser.extract_text(temp_path)
structure = pdf_parser.extract_structure(temp_path)
translated = translator.translate(text_content, src="en", tgt="zh")
html = generate_compare_html(text_content, translated, structure)

os.remove(temp_path)
return HTMLResponse(content=html)


@app.post("/translate/doi")
async def translate_doi(doi: str = Form(...)):
metadata = fetch_crossref_doi(doi)
if not metadata:
return HTMLResponse(content="<h1>DOI 未找到</h1>", status_code=404)

arxiv_id = metadata.get("arxiv_id")
if arxiv_id:
latex_src = fetch_arxiv_latex(arxiv_id)
if latex_src:
parsed = latex_parser.parse(latex_src)
translated = translator.translate_latex(parsed, src="en", tgt="zh")
html = generate_compare_html(parsed["text"], translated, parsed["structure"])
return HTMLResponse(content=html)

return HTMLResponse(content="<h1>未找到 LaTeX 源码</h1>", status_code=404)


@app.post("/translate/arxiv")
async def translate_arxiv(arxiv_id: str = Form(...)):
latex_src = fetch_arxiv_latex(arxiv_id)
if not latex_src:
return HTMLResponse(content="<h1>arXiv 论文未找到</h1>", status_code=404)

parsed = latex_parser.parse(latex_src)
translated = translator.translate_latex(parsed, src="en", tgt="zh")
html = generate_compare_html(parsed["text"], translated, parsed["structure"])
return HTMLResponse(content=html)


def generate_compare_html(original, translated, structure=None):
return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>论文翻译对比</title>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Georgia', serif; line-height: 1.6; }}
.container {{ display: flex; height: 100vh; }}
.panel {{ flex: 1; padding: 20px; overflow-y: auto; }}
.left {{ border-right: 2px solid #333; background: #fafafa; }}
.right {{ background: #f0f7ff; }}
.header {{ position: fixed; top: 0; left: 0; right: 0; background: #333; color: white; padding: 10px 20px; z-index: 100; }}
.content {{ margin-top: 50px; }}
.sync-scroll {{ position: fixed; bottom: 20px; right: 20px; padding: 10px 20px; background: #333; color: white; border: none; cursor: pointer; border-radius: 5px; }}
</style>
</head>
<body>
<div class="header"><strong>📄 论文翻译对比</strong> | 左：原文 | 右：译文</div>
<div class="container content">
<div class="panel left">{original}</div>
<div class="panel right">{translated}</div>
</div>
<button class="sync-scroll" onclick="toggleSync()">🔗 同步滚动：开</button>
<script>
let syncEnabled = true;
const leftPanel = document.querySelector('.left');
const rightPanel = document.querySelector('.right');
function toggleSync() {{
syncEnabled = !syncEnabled;
document.querySelector('.sync-scroll').textContent = syncEnabled ? '🔗 同步滚动：开' : '🔓 同步滚动：关';
}}
leftPanel.addEventListener('scroll', () => {{
if (syncEnabled) {{
const ratio = leftPanel.scrollTop / (leftPanel.scrollHeight - leftPanel.clientHeight);
rightPanel.scrollTop = ratio * (rightPanel.scrollHeight - rightPanel.clientHeight);
}}
}});
</script>
</body>
</html>
"""


if __name__ == "__main__":
import uvicorn
uvicorn.run(app, host="0.0.0.0", port=8000)