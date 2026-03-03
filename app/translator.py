"""
翻译模块 - 使用 Google Translate 免费接口
"""

import re
from typing import Dict, Any
from deep_translator import GoogleTranslator


class Translator:
def __init__(self):
self.translator_en_zh = GoogleTranslator(source='en', target='zh-CN')
self.translator_zh_en = GoogleTranslator(source='zh-CN', target='en')

def translate(self, text: str, src: str = "en", tgt: str = "zh") -> str:
translator = self.translator_en_zh if src == "en" else self.translator_zh_en
paragraphs = text.split('\n\n')
translated = []
for para in paragraphs:
if len(para.strip()) < 3:
translated.append(para)
else:
try:
translated.append(translator.translate(para))
except:
translated.append(f"[翻译错误：{para}]")
return '\n\n'.join(translated)

def translate_latex(self, parsed: Dict[str, Any], src: str = "en", tgt: str = "zh") -> str:
source = parsed["source"]
protected = []

# 保护数学公式
for i, match in enumerate(re.finditer(r'(\$.+?\$|\\begin\{equation\}.+?\\end\{equation\})', source, re.DOTALL)):
protected.append({"placeholder": f"__MATH_{i}__", "content": match.group(1)})
source = source.replace(match.group(1), f"__MATH_{i}__", 1)

# 保护引用
for i, match in enumerate(re.finditer(r'(\\cite\{[^}]+\}|\\label\{[^}]+\}|\\ref\{[^}]+\})', source)):
protected.append({"placeholder": f"__REF_{i}__", "content": match.group(1)})
source = source.replace(match.group(1), f"__REF_{i}__", 1)

# 翻译
translated = self.translate(source, src, tgt)

# 恢复
for item in reversed(protected):
translated = translated.replace(item["placeholder"], item["content"])

return translated