"""
MoE智能问答系统配置文件
"""

import os
from typing import Dict, Any

class Config:
    """应用配置类"""
    
    # 基础配置
    APP_NAME = "MoE智能问答系统"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # 服务器配置
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    # Ollama配置
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "https://unquashed-ideally-cindy.ngrok-free.dev")
    OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", 120))
    
    # 模型配置
    MODELS = {
        "text_expert": {
            "name": "gemma3:1b",
            "type": "text",
            "description": "轻量级文本生成模型，适合快速文本问答",
            "capabilities": ["文本问答", "代码生成", "技术解释", "逻辑推理"],
            "temperature": 0.7,
            "max_tokens": 1000
        },
        "vision_expert": {
            "name": "gemma3:4b",
            "type": "multimodal", 
            "description": "多模态模型，支持图像理解和文本生成",
            "capabilities": ["图像识别", "物体检测", "场景分析", "视觉问答"],
            "temperature": 0.7,
            "max_tokens": 1000
        }
    }
    
    # 图像处理配置
    IMAGE_CONFIG = {
        "max_size": int(os.getenv("IMAGE_MAX_SIZE", 2048)),
        "min_size": int(os.getenv("IMAGE_MIN_SIZE", 64)),
        "max_file_size": int(os.getenv("IMAGE_MAX_FILE_SIZE", 10 * 1024 * 1024)),  # 10MB
        "supported_formats": ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'],
        "quality": int(os.getenv("IMAGE_QUALITY", 85))
    }
    
    # 路由配置
    ROUTING_CONFIG = {
        "confidence_threshold": float(os.getenv("CONFIDENCE_THRESHOLD", 0.5)),
        "default_model": os.getenv("DEFAULT_MODEL", "gemma3:1b"),
        "fallback_model": os.getenv("FALLBACK_MODEL", "gemma3:4b")
    }
    
    # 日志配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # 安全配置
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")
    
    # 缓存配置
    CACHE_TTL = int(os.getenv("CACHE_TTL", 300))  # 5分钟
    
    @classmethod
    def get_model_config(cls, model_name: str) -> Dict[str, Any]:
        """获取模型配置"""
        for model_type, config in cls.MODELS.items():
            if config["name"] == model_name:
                return config
        return {}
    
    @classmethod
    def validate_config(cls) -> bool:
        """验证配置"""
        try:
            # 验证端口
            if not (1 <= cls.PORT <= 65535):
                raise ValueError(f"无效端口: {cls.PORT}")
            
            # 验证图像配置
            if cls.IMAGE_CONFIG["max_size"] <= cls.IMAGE_CONFIG["min_size"]:
                raise ValueError("最大图像尺寸必须大于最小尺寸")
            
            # 验证模型配置
            for model_type, config in cls.MODELS.items():
                if not config.get("name"):
                    raise ValueError(f"模型 {model_type} 缺少名称")
            
            return True
        except Exception as e:
            print(f"配置验证失败: {e}")
            return False

# 创建全局配置实例
config = Config()

# 验证配置
if not config.validate_config():
    raise RuntimeError("配置验证失败，请检查配置文件")
