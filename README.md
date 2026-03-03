# 论文翻译工具 📄

LaTeX 论文中英文对照翻译工具，保持格式、公式、图表位置不变。

## 快速开始

### 1. 安装 Python

确保已安装 Python 3.8+，并勾选"Add Python to PATH"。

### 2. 安装依赖

打开命令提示符（cmd），进入项目目录：
```cmd
cd C:\wangyaheng\Software\Openclaw 工具\论文翻译
pip install -r requirements.txt
3. 启动服务
双击 start.bat 或运行：
cd app
python main.py
4. 访问
浏览器打开：http://localhost:8000
功能
PDF 上传：直接上传 PDF 文件翻译
DOI 查询：输入 DOI 号自动获取论文
arXiv ID：输入 arXiv 编号直接下载源码
项目结构
论文翻译/
├── app/
│   ├── main.py          # FastAPI 主应用
│   ├── parser.py        # LaTeX/PDF 解析器
│   ├── translator.py    # 翻译模块
│   └── fetcher.py       # 数据获取
├── templates/
│   └── index.html       # 前端页面
├── static/              # 静态资源
├── requirements.txt     # 依赖
├── start.bat           # 启动脚本
└── README.md