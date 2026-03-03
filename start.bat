@echo off
echo 🚀 启动论文翻译工具...

echo 📦 检查 Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

echo 📦 安装依赖...
pip install -r requirements.txt -q

echo 🌐 启动服务...
echo 访问地址：http://localhost:8000
echo.
cd app
python main.py

pause