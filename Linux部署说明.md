# MoE智能问答系统 Linux部署说明

## 项目概述
本项目是一个基于FastAPI的MoE（专家混合）智能问答系统，支持文本和图像处理功能。已针对Linux服务器环境进行了适配，模型调用功能已暂时屏蔽，等待配置外部ollama API。

## 系统要求
- Ubuntu 20.04+ 或兼容的Linux发行版
- Python 3.8+
- 至少2GB可用内存
- 网络连接（用于下载依赖包）

## 快速启动

### 1. 使用启动脚本（推荐）
```bash
# 进入项目目录
cd /AIChart

# 运行启动脚本
./start.sh
```

### 2. 手动启动
```bash
# 进入项目目录
cd /AIChart

# 激活虚拟环境
source venv/bin/activate

# 启动应用
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 访问地址
- **Web界面**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **系统状态**: http://localhost:8000/api/status

## 功能特性

### 已实现功能
- ✅ Web界面（基于FastAPI + Jinja2）
- ✅ 用户认证系统
- ✅ 图像上传和处理
- ✅ MoE路由系统
- ✅ 内存管理
- ✅ 数据库支持（MySQL）
- ✅ 模拟响应模式

### 已屏蔽功能
- ❌ Ollama模型调用（等待配置外部API）
- ❌ 实际AI模型推理

## 配置说明

### 环境变量
可以通过环境变量配置系统参数：

```bash
# 服务器配置
export HOST=0.0.0.0
export PORT=8000

# 调试模式
export DEBUG=True

# 日志级别
export LOG_LEVEL=INFO
```

### 数据库配置
系统支持MySQL数据库，配置在 `database.py` 中：

```python
# 数据库连接配置
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "password",
    "database": "moe_system"
}
```

## 项目结构
```
/AIChart/
├── main.py                 # 主应用程序
├── start.py               # Python启动脚本
├── start.sh               # Linux启动脚本
├── config.py              # 配置文件
├── ollama_client.py       # Ollama客户端（已屏蔽）
├── moe_router.py          # MoE路由系统
├── image_processor.py     # 图像处理器
├── memory_manager.py      # 内存管理器
├── database.py            # 数据库管理
├── auth.py                # 认证系统
├── requirements.txt       # Python依赖
├── templates/             # HTML模板
├── static/                # 静态文件
└── venv/                  # Python虚拟环境
```

## 故障排除

### 常见问题

1. **权限问题**
   ```bash
   # 修改文件权限
   sudo chown -R $USER:$USER /AIChart
   chmod +x start.sh
   ```

2. **Python依赖问题**
   ```bash
   # 重新安装依赖
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **端口占用**
   ```bash
   # 检查端口占用
   netstat -tlnp | grep 8000
   
   # 杀死占用进程
   pkill -f uvicorn
   ```

4. **虚拟环境问题**
   ```bash
   # 重新创建虚拟环境
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

### 日志查看
应用日志会显示在控制台，包括：
- 启动信息
- 请求处理
- 错误信息
- 模拟响应状态

## 后续配置

### 配置外部Ollama API
当需要启用实际模型调用时，需要：

1. 修改 `ollama_client.py` 中的 `base_url`
2. 取消屏蔽相关功能
3. 配置内网穿透访问外部ollama服务

### 生产环境部署
建议使用以下工具进行生产部署：
- **Gunicorn**: WSGI服务器
- **Nginx**: 反向代理
- **Systemd**: 服务管理
- **Docker**: 容器化部署

## 技术支持
如有问题，请检查：
1. 系统日志
2. 应用日志
3. 网络连接
4. 依赖包版本

## 更新日志
- **v1.0.0**: 初始版本，支持模拟响应模式
- 屏蔽ollama调用功能
- 适配Linux服务器环境
- 创建虚拟环境支持
