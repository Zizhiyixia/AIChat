#!/bin/bash

# MoE智能问答系统 Linux启动脚本
# 适用于Linux服务器环境

echo "🚀 启动MoE智能问答系统 (Linux版本)"
echo "================================================"

# 检查Python版本
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+' | head -1)
if [ -z "$python_version" ]; then
    echo "❌ 未找到Python3，请先安装Python 3.8或更高版本"
    exit 1
fi

echo "✅ Python版本: $python_version"

# 检查是否在正确的目录
if [ ! -f "main.py" ]; then
    echo "❌ 未找到main.py文件，请确保在正确的项目目录中运行此脚本"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ 虚拟环境创建失败"
        exit 1
    fi
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 检查Python依赖
echo "检查Python依赖..."
python -c "
import sys
required_modules = ['fastapi', 'uvicorn', 'requests', 'PIL', 'cv2', 'numpy', 'pymysql', 'jwt', 'cryptography', 'jinja2', 'aiofiles']
missing_modules = []

for module in required_modules:
    try:
        if module == 'PIL':
            import PIL
        elif module == 'cv2':
            import cv2
        elif module == 'jwt':
            import jwt
        else:
            __import__(module)
    except ImportError:
        missing_modules.append(module)

if missing_modules:
    print(f'❌ 缺少依赖: {missing_modules}')
    print('正在安装依赖...')
    import subprocess
    result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                          capture_output=True, text=True)
    if result.returncode != 0:
        print(f'❌ 依赖安装失败: {result.stderr}')
        sys.exit(1)
    else:
        print('✅ 依赖安装完成')
else:
    print('✅ Python依赖检查通过')
"

if [ $? -ne 0 ]; then
    echo "❌ 依赖检查失败"
    exit 1
fi

# 创建必要的目录
mkdir -p static
mkdir -p templates

# 设置环境变量
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 启动应用
echo ""
echo "🎉 系统准备就绪，正在启动Web服务..."
echo "================================================"
echo "📱 Web界面: http://localhost:8000"
echo "🔧 API文档: http://localhost:8000/docs"
echo "💡 按 Ctrl+C 停止服务"
echo "================================================"

# 启动FastAPI应用
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
