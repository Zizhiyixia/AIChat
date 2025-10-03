"""
Ollama模型客户端
提供与本地ollama服务的接口
"""

import requests
import base64
import json
import logging
from typing import Dict, List, Optional, Any
from PIL import Image
import io
from config import Config

class OllamaClient:
    """Ollama客户端"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or Config.OLLAMA_BASE_URL
        self.timeout = Config.OLLAMA_TIMEOUT
        self.logger = logging.getLogger(__name__)
        
        # 模型配置
        self.models = {
            "gemma3:1b": {
                "name": "gemma3:1b",
                "type": "text",
                "description": "轻量级文本生成模型，适合快速文本问答"
            },
            "gemma3:4b": {
                "name": "gemma3:4b", 
                "type": "multimodal",
                "description": "多模态模型，支持图像理解和文本生成"
            }
        }
    
    def check_connection(self) -> bool:
        """检查ollama服务连接"""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=self.timeout,
                headers={"ngrok-skip-browser-warning": "true"}
            )
            return response.status_code == 200
        except Exception as e:
            self.logger.error(f"Ollama连接检查失败: {e}")
            return False
    
    def list_models(self) -> List[Dict[str, Any]]:
        """获取可用模型列表"""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=self.timeout,
                headers={"ngrok-skip-browser-warning": "true"}
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("models", [])
            else:
                self.logger.error(f"获取模型列表失败: {response.status_code}")
                return []
        except Exception as e:
            self.logger.error(f"获取模型列表异常: {e}")
            return []
    
    def is_model_available(self, model_name: str) -> bool:
        """检查模型是否可用"""
        try:
            models = self.list_models()
            return any(model.get("name") == model_name for model in models)
        except Exception as e:
            self.logger.error(f"检查模型可用性失败: {e}")
            return False
    
    def _encode_image(self, image_path: str) -> str:
        """将图像编码为base64字符串"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            self.logger.error(f"图像编码失败: {e}")
            return ""
    
    def _process_image(self, image_data: bytes) -> str:
        """处理图像数据并编码为base64"""
        try:
            # 使用PIL处理图像
            image = Image.open(io.BytesIO(image_data))
            
            # 转换为RGB格式（如果需要）
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 调整图像大小（可选，避免过大）
            max_size = 1024
            if max(image.size) > max_size:
                image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            # 编码为base64
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=85)
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
        except Exception as e:
            self.logger.error(f"图像处理失败: {e}")
            return ""
    
    def generate_text(self, model_name: str, prompt: str, **kwargs) -> str:
        """
        生成文本响应
        
        Args:
            model_name: 模型名称
            prompt: 输入提示
            **kwargs: 其他参数
            
        Returns:
            str: 生成的文本
        """
        try:
            payload = {
                "model": model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": kwargs.get('temperature', 0.7),
                    "num_predict": kwargs.get('max_tokens', 1000)
                }
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
                headers={"ngrok-skip-browser-warning": "true"}
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("response", "无响应")
            else:
                self.logger.error(f"文本生成失败: {response.status_code} - {response.text}")
                return f"生成失败: {response.status_code}"
                
        except Exception as e:
            self.logger.error(f"文本生成异常: {e}")
            return f"生成异常: {str(e)}"
    
    def generate_with_image(self, model_name: str, prompt: str, image_data: bytes, **kwargs) -> str:
        """
        使用图像生成响应
        
        Args:
            model_name: 模型名称
            prompt: 输入提示
            image_data: 图像数据
            **kwargs: 其他参数
            
        Returns:
            str: 生成的文本
        """
        try:
            # 处理图像数据
            image_base64 = self._process_image(image_data)
            if not image_base64:
                return "图像处理失败"
            
            payload = {
                "model": model_name,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False,
                "options": {
                    "temperature": kwargs.get('temperature', 0.7),
                    "num_predict": kwargs.get('max_tokens', 1000)
                }
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
                headers={"ngrok-skip-browser-warning": "true"}
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("response", "无响应")
            else:
                self.logger.error(f"图像生成失败: {response.status_code} - {response.text}")
                return f"生成失败: {response.status_code}"
                
        except Exception as e:
            self.logger.error(f"图像生成异常: {e}")
            return f"生成异常: {str(e)}"
    
    def chat(self, model_name: str, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        聊天对话
        
        Args:
            model_name: 模型名称
            messages: 消息列表
            **kwargs: 其他参数
            
        Returns:
            str: 响应文本
        """
        try:
            payload = {
                "model": model_name,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": kwargs.get('temperature', 0.7),
                    "num_predict": kwargs.get('max_tokens', 1000)
                }
            }
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
                headers={"ngrok-skip-browser-warning": "true"}
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("message", {}).get("content", "无响应")
            else:
                self.logger.error(f"聊天失败: {response.status_code} - {response.text}")
                return f"聊天失败: {response.status_code}"
                
        except Exception as e:
            self.logger.error(f"聊天异常: {e}")
            return f"聊天异常: {str(e)}"
    
    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """获取模型信息"""
        return self.models.get(model_name, {})

# 创建全局客户端实例
ollama_client = OllamaClient()
