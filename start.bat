@echo off
chcp 65001 >nul
title MoE智能问答系统

echo.
echo ========================================
echo    MoE智能问答系统启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

echo ✅ Python已安装

REM 检查ollama是否安装
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Ollama未安装
    echo 请访问 https://ollama.ai/ 下载安装Ollama
    pause
    exit /b 1
)

echo ✅ Ollama已安装

REM 检查并终止占用端口8000的进程
echo 检查端口8000状态...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo 发现进程 %%a 占用端口8000，正在终止...
    taskkill /f /pid %%a >nul 2>&1
)

REM 启动ollama服务（如果未运行）
echo 检查Ollama服务状态...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo 启动Ollama服务...
    start /b ollama serve
    timeout /t 5 /nobreak >nul
)

REM 启动Python应用
echo.
echo 🚀 启动MoE智能问答系统...
echo.
echo 📱 Web界面: http://localhost:8000
echo 🔧 API文档: http://localhost:8000/docs
echo 💡 按 Ctrl+C 停止服务
echo.

python start.py

pause
