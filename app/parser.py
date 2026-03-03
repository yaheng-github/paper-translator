"""
LaTeX 和 PDF 解析器
"""

import re
import pdfplumber
from typing import Dict, List, Any


class LaTeXParser:
CMD_PATTERN = re.compile(r'\\[a-zA-Z@]+(?:\[[^\]]*\])?(?:\{[^}]*\})*')
ENV_PATTERN = re.compile(r'\\begin\{([a-zA-Z*]+)\}(.*?)\\end\{\1\}', re.DOTALL)

def parse(self, latex_src: str) -> Dict[str, Any]:
text_only = self._extract_text_only(latex_src)
structure = self._build_structure(latex_src)
return {"source": latex_src, "text": text_only, "structure": structure}

def _extract_text_only(self, latex_src: str) -> str:
text = re.sub(r'%.*$', '', latex_src, flags=re.MULTILINE)
text = re.sub(r'\\(?:textbf|textit|textsc|textrm|textsf|texttt|emph)\{([^}]+)\}', r'\1', text)
text = re.sub(r'\\(?:section|subsection|subsubsection|paragraph)\{([^}]+)\}', r'\1\n', text)
text = re.sub(r'\\[a-zA-Z@]+\{([^}]+)\}', r'\1', text)
text = re.sub(r'\\[a-zA-Z@]+', '', text)
text = re.sub(r'\\begin\{[a-zA-Z*]+\}', '\n', text)
text = re.sub(r'\\end\{[a-zA-Z*]+\}', '\n', text)
return re.sub(r'\s+', ' ', text).strip()

def _build_structure(self, latex_src: str) -> list:
structure = []
sections = re.finditer(r'\\(part|chapter|section|subsection|subsubsection)\{([^}]+)\}', latex_src)
for match in sections:
structure.append({"type": "section", "level": match.group(1), "title": match.group(2)})
return structure


class PDFParser:
def extract_text(self, pdf_path: str) -> str:
text = ""
with pdfplumber.open(pdf_path) as pdf:
for page in pdf.pages:
page_text = page.extract_text()
if page_text:
text += page_text + "\n\n"
return text.strip()

def extract_structure(self, pdf_path: str) -> Dict[str, Any]:
return {"pages": [], "headings": []}