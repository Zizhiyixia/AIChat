# MoE智能问答系统

基于专家混合（Mixture of Experts）的智能问答系统，支持文本问答和图像识别。

## 功能特性

- **智能路由**: 根据问题类型自动选择合适的模型
- **文本问答**: 使用gemma3:1b模型处理纯文本问题
- **图像识别**: 使用gemma3:4b模型处理图像相关问题
- **Web界面**: 提供友好的可视化界面
- **多模态支持**: 支持文本和图像输入
- **内存优化**: 针对6GB显存优化，避免内存不足

## 安装和运行

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 确保ollama服务正在运行，并且已安装以下模型：
   - gpt-oss:20b
   - gemma3:4b

3. 启动应用：
```bash
python main.py
```

4. 访问Web界面：http://localhost:8000

## 模型要求

- gemma3:1b: 用于处理文本问答（轻量级，约1GB显存）
- gemma3:4b: 用于处理图像识别和检测（约4GB显存）

## API接口

- POST /api/chat: 发送文本消息
- POST /api/upload: 上传图像文件
- GET /: 访问Web界面
