"""
MoE (Mixture of Experts) 路由系统
根据问题类型和内容智能选择最适合的模型
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum

class ModelType(Enum):
    """模型类型枚举"""
    TEXT_EXPERT = "gemma3:1b"  # 文本专家模型
    VISION_EXPERT = "gemma3:4b"  # 视觉专家模型

class QuestionType(Enum):
    """问题类型枚举"""
    TEXT_ONLY = "text_only"
    IMAGE_ANALYSIS = "image_analysis"
    MIXED = "mixed"

class MoERouter:
    """专家混合路由系统"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 图像相关关键词
        self.image_keywords = [
            "图片", "图像", "照片", "画", "图", "视觉", "识别", "检测", "分析",
            "看", "显示", "展示", "描述", "什么", "这是", "那个", "颜色",
            "形状", "大小", "位置", "数量", "物体", "人脸", "文字", "场景",
            "image", "picture", "photo", "visual", "see", "show", "display",
            "describe", "what", "this", "that", "color", "shape", "size",
            "object", "face", "text", "scene", "detect", "recognize", "analyze"
        ]
        
        # 文本问答关键词
        self.text_keywords = [
            "解释", "说明", "如何", "为什么", "什么是", "怎么", "方法", "步骤",
            "原因", "原理", "概念", "定义", "区别", "比较", "优缺点", "建议",
            "推荐", "选择", "计算", "公式", "算法", "代码", "编程", "技术",
            "explain", "how", "why", "what", "method", "step", "reason",
            "concept", "definition", "difference", "compare", "advantage",
            "recommend", "suggest", "choose", "calculate", "formula", "algorithm",
            "code", "programming", "technical"
        ]
        
        # 模型路由规则
        self.routing_rules = {
            ModelType.TEXT_EXPERT: {
                "keywords": self.text_keywords,
                "patterns": [
                    r"如何.*",
                    r"为什么.*",
                    r"什么是.*",
                    r"怎么.*",
                    r"解释.*",
                    r"说明.*",
                    r"计算.*",
                    r"编程.*",
                    r"代码.*",
                    r"算法.*",
                    r"技术.*",
                    r"方法.*"
                ]
            },
            ModelType.VISION_EXPERT: {
                "keywords": self.image_keywords,
                "patterns": [
                    r"图片.*",
                    r"图像.*",
                    r"照片.*",
                    r"看.*",
                    r"显示.*",
                    r"识别.*",
                    r"检测.*",
                    r"分析.*",
                    r"描述.*",
                    r"这个.*",
                    r"那个.*",
                    r"里面.*"
                ]
            }
        }
    
    def analyze_question(self, question: str, has_image: bool = False) -> QuestionType:
        """
        分析问题类型
        
        Args:
            question: 用户问题
            has_image: 是否包含图像
            
        Returns:
            QuestionType: 问题类型
        """
        question_lower = question.lower()
        
        # 如果包含图像，优先考虑图像分析
        if has_image:
            return QuestionType.IMAGE_ANALYSIS
        
        # 检查图像相关关键词
        image_score = self._calculate_keyword_score(question_lower, self.image_keywords)
        
        # 检查文本相关关键词
        text_score = self._calculate_keyword_score(question_lower, self.text_keywords)
        
        # 检查正则模式匹配
        image_pattern_score = self._calculate_pattern_score(question, ModelType.VISION_EXPERT)
        text_pattern_score = self._calculate_pattern_score(question, ModelType.TEXT_EXPERT)
        
        # 综合评分
        total_image_score = image_score + image_pattern_score
        total_text_score = text_score + text_pattern_score
        
        self.logger.info(f"问题分析 - 图像得分: {total_image_score}, 文本得分: {total_text_score}")
        
        # 如果图像得分明显高于文本得分，选择图像分析
        if total_image_score > total_text_score + 0.5:
            return QuestionType.IMAGE_ANALYSIS
        elif total_text_score > total_image_score + 0.5:
            return QuestionType.TEXT_ONLY
        else:
            return QuestionType.MIXED
    
    def route_question(self, question: str, has_image: bool = False) -> Tuple[ModelType, float]:
        """
        路由问题到合适的模型
        
        Args:
            question: 用户问题
            has_image: 是否包含图像
            
        Returns:
            Tuple[ModelType, float]: (选择的模型, 置信度)
        """
        question_type = self.analyze_question(question, has_image)
        
        if question_type == QuestionType.IMAGE_ANALYSIS:
            return ModelType.VISION_EXPERT, 0.9
        elif question_type == QuestionType.TEXT_ONLY:
            return ModelType.TEXT_EXPERT, 0.9
        else:  # MIXED
            # 对于混合类型，根据具体内容决定
            question_lower = question.lower()
            
            # 如果包含明显的图像关键词，选择视觉模型
            if any(keyword in question_lower for keyword in ["图片", "图像", "照片", "看", "显示"]):
                return ModelType.VISION_EXPERT, 0.7
            else:
                return ModelType.TEXT_EXPERT, 0.7
    
    def _calculate_keyword_score(self, text: str, keywords: List[str]) -> float:
        """计算关键词匹配得分"""
        score = 0.0
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword in text_lower:
                # 根据关键词长度和重要性给分
                if len(keyword) > 3:
                    score += 0.3
                else:
                    score += 0.1
        
        return min(score, 1.0)  # 限制最大得分为1.0
    
    def _calculate_pattern_score(self, text: str, model_type: ModelType) -> float:
        """计算正则模式匹配得分"""
        score = 0.0
        patterns = self.routing_rules[model_type]["patterns"]
        
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                score += 0.2
        
        return min(score, 1.0)  # 限制最大得分为1.0
    
    def get_model_info(self, model_type: ModelType) -> Dict[str, str]:
        """获取模型信息"""
        model_info = {
            ModelType.TEXT_EXPERT: {
                "name": "文本专家模型",
                "model": "gemma3:1b",
                "description": "轻量级模型，专门处理文本问答、解释、编程等技术问题",
                "capabilities": ["文本问答", "代码生成", "技术解释", "逻辑推理"]
            },
            ModelType.VISION_EXPERT: {
                "name": "视觉专家模型", 
                "model": "gemma3:4b",
                "description": "多模态模型，专门处理图像识别、检测、分析等视觉任务",
                "capabilities": ["图像识别", "物体检测", "场景分析", "视觉问答"]
            }
        }
        
        return model_info.get(model_type, {})

# 创建全局路由实例
moe_router = MoERouter()
