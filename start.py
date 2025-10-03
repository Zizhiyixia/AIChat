#!/usr/bin/env python3
"""
MoE智能问答系统启动脚本
"""

import sys
import os
import subprocess
import time
import requests
from pathlib import Path

def check_ollama_service():
    """检查ollama服务是否运行 - 已屏蔽"""
    # 屏蔽ollama服务检查，直接返回True
    return True

def check_required_models():
    """检查必需的模型是否已安装 - 已屏蔽"""
    # 屏蔽模型检查，返回空列表表示没有缺失模型
    return []

def install_model(model_name):
    """安装模型 - 已屏蔽"""
    # 屏蔽模型安装功能
    print(f"模型安装功能已屏蔽: {model_name}")
    return True

def main():
    """主函数"""
    print("🚀 启动MoE智能问答系统")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        sys.exit(1)
    
    # 屏蔽ollama相关检查
    print("✅ 模型调用功能已屏蔽，跳过ollama检查")
    print("✅ 系统将在模拟模式下运行")
    
    # 检查Python依赖
    print("检查Python依赖...")
    try:
        import fastapi
        import uvicorn
        import requests
        import PIL
        import cv2
        import numpy
        import pymysql
        import jwt
        import cryptography
        import jinja2
        import aiofiles
        print("✅ Python依赖检查通过")
    except ImportError as e:
        print(f"❌ 缺少Python依赖: {e}")
        print("正在安装依赖...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
            print("✅ 依赖安装完成")
        except subprocess.CalledProcessError:
            print("❌ 依赖安装失败，请手动安装")
            print("   运行命令: pip install -r requirements.txt")
            sys.exit(1)
    
    # 启动应用
    print("\n🎉 系统准备就绪，正在启动Web服务...")
    print("=" * 50)
    print("📱 Web界面: http://localhost:8000")
    print("🔧 API文档: http://localhost:8000/docs")
    print("💡 按 Ctrl+C 停止服务")
    print("=" * 50)
    
    try:
        # 启动FastAPI应用
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
