"""
内存管理模块
用于管理ollama模型的内存使用，避免显存不足
"""

import requests
import logging
from typing import List, Dict, Any

class MemoryManager:
    """内存管理器"""
    
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.logger = logging.getLogger(__name__)
        
        # 模型内存需求估算 (MB)
        self.model_memory_requirements = {
            "gemma3:1b": 1000,     # 约1GB
            "gemma3:4b": 4000,     # 约4GB
            "gpt-oss:20b": 14000   # 约14GB (已弃用)
        }
        
        # 系统可用显存 (MB) - RTX 3060 6GB
        self.available_vram = 6144
        
        # 推荐的模型组合
        self.recommended_combinations = [
            ["gemma3:1b"],  # 单独使用1B模型
            ["gemma3:4b"],  # 单独使用4B模型
            ["gemma3:1b", "gemma3:4b"]  # 同时使用两个模型 (总计5GB)
        ]
    
    def get_running_models(self) -> List[Dict[str, Any]]:
        """获取当前运行的模型"""
        try:
            response = requests.get(f"{self.ollama_url}/api/ps", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.logger.info(f"获取到运行模型: {data}")
                return data.get("models", [])
            else:
                self.logger.warning(f"获取运行模型失败，状态码: {response.status_code}")
                return []
        except Exception as e:
            self.logger.error(f"获取运行模型失败: {e}")
            return []
    
    def calculate_memory_usage(self) -> Dict[str, Any]:
        """计算当前内存使用情况"""
        running_models = self.get_running_models()
        
        total_memory_used = 0
        model_details = []
        
        for model in running_models:
            model_name = model.get("name", "")
            memory_used = self.model_memory_requirements.get(model_name, 0)
            total_memory_used += memory_used
            
            model_details.append({
                "name": model_name,
                "memory_used": memory_used,
                "context": model.get("context_size", 0)
            })
        
        return {
            "total_memory_used": total_memory_used,
            "available_memory": self.available_vram - total_memory_used,
            "memory_usage_percent": (total_memory_used / self.available_vram) * 100,
            "models": model_details
        }
    
    def can_load_model(self, model_name: str) -> bool:
        """检查是否可以加载指定模型"""
        memory_info = self.calculate_memory_usage()
        required_memory = self.model_memory_requirements.get(model_name, 0)
        
        return memory_info["available_memory"] >= required_memory
    
    def stop_model(self, model_name: str) -> bool:
        """停止指定模型"""
        try:
            # 使用ollama stop命令
            import subprocess
            result = subprocess.run(
                ["ollama", "stop", model_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except Exception as e:
            self.logger.error(f"停止模型 {model_name} 失败: {e}")
            return False
    
    def optimize_memory_for_model(self, target_model: str) -> bool:
        """为指定模型优化内存"""
        if self.can_load_model(target_model):
            return True
        
        # 需要释放内存
        memory_info = self.calculate_memory_usage()
        required_memory = self.model_memory_requirements.get(target_model, 0)
        
        # 按内存使用量排序，优先停止占用内存大的模型
        models_to_stop = sorted(
            memory_info["models"],
            key=lambda x: x["memory_used"],
            reverse=True
        )
        
        freed_memory = 0
        for model in models_to_stop:
            if freed_memory >= required_memory:
                break
            
            if self.stop_model(model["name"]):
                freed_memory += model["memory_used"]
                self.logger.info(f"已停止模型 {model['name']}，释放内存 {model['memory_used']}MB")
        
        return self.can_load_model(target_model)
    
    def get_memory_status(self) -> str:
        """获取内存状态描述"""
        memory_info = self.calculate_memory_usage()
        
        status = f"显存使用: {memory_info['total_memory_used']}MB / {self.available_vram}MB "
        status += f"({memory_info['memory_usage_percent']:.1f}%)\n"
        
        if memory_info["models"]:
            status += "运行中的模型:\n"
            for model in memory_info["models"]:
                status += f"  - {model['name']}: {model['memory_used']}MB\n"
        else:
            status += "当前没有运行中的模型\n"
        
        return status

# 创建全局内存管理器实例
memory_manager = MemoryManager()
