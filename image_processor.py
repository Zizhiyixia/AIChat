"""
图像处理模块
提供图像预处理、格式转换、质量检测等功能
"""

import cv2
import numpy as np
from PIL import Image, ImageOps
import io
import logging
from typing import Tuple, Optional, Dict, Any
import base64

class ImageProcessor:
    """图像处理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 支持的图像格式
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        
        # 图像质量参数
        self.max_size = 2048  # 最大尺寸
        self.min_size = 64    # 最小尺寸
        self.max_file_size = 10 * 1024 * 1024  # 10MB
    
    def validate_image(self, image_data: bytes) -> Tuple[bool, str]:
        """
        验证图像数据
        
        Args:
            image_data: 图像字节数据
            
        Returns:
            Tuple[bool, str]: (是否有效, 错误信息)
        """
        try:
            # 检查文件大小
            if len(image_data) > self.max_file_size:
                return False, f"图像文件过大，最大支持{self.max_file_size // (1024*1024)}MB"
            
            # 尝试打开图像
            image = Image.open(io.BytesIO(image_data))
            
            # 检查图像尺寸
            width, height = image.size
            if width < self.min_size or height < self.min_size:
                return False, f"图像尺寸过小，最小支持{self.min_size}x{self.min_size}像素"
            
            if width > self.max_size or height > self.max_size:
                return False, f"图像尺寸过大，最大支持{self.max_size}x{self.max_size}像素"
            
            # 检查图像格式
            if image.format.lower() not in ['jpeg', 'jpg', 'png', 'bmp', 'tiff', 'webp']:
                return False, f"不支持的图像格式: {image.format}"
            
            return True, "图像验证通过"
            
        except Exception as e:
            return False, f"图像验证失败: {str(e)}"
    
    def preprocess_image(self, image_data: bytes, target_size: Optional[Tuple[int, int]] = None) -> bytes:
        """
        预处理图像
        
        Args:
            image_data: 原始图像数据
            target_size: 目标尺寸 (width, height)
            
        Returns:
            bytes: 处理后的图像数据
        """
        try:
            # 打开图像
            image = Image.open(io.BytesIO(image_data))
            
            # 转换为RGB格式
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 自动旋转（基于EXIF信息）
            image = ImageOps.exif_transpose(image)
            
            # 调整尺寸
            if target_size:
                image = image.resize(target_size, Image.Resampling.LANCZOS)
            else:
                # 自动调整到合适尺寸
                image = self._auto_resize(image)
            
            # 保存为JPEG格式
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=85, optimize=True)
            
            return output.getvalue()
            
        except Exception as e:
            self.logger.error(f"图像预处理失败: {e}")
            return image_data  # 返回原始数据
    
    def _auto_resize(self, image: Image.Image) -> Image.Image:
        """自动调整图像尺寸"""
        width, height = image.size
        
        # 如果图像过大，按比例缩小
        if max(width, height) > self.max_size:
            ratio = self.max_size / max(width, height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
    
    def enhance_image(self, image_data: bytes) -> bytes:
        """
        增强图像质量
        
        Args:
            image_data: 图像数据
            
        Returns:
            bytes: 增强后的图像数据
        """
        try:
            # 使用OpenCV进行图像增强
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                return image_data
            
            # 转换为RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # 应用CLAHE（对比度限制自适应直方图均衡化）
            lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            lab = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            
            # 转换回PIL图像
            pil_image = Image.fromarray(enhanced)
            
            # 保存
            output = io.BytesIO()
            pil_image.save(output, format='JPEG', quality=90)
            
            return output.getvalue()
            
        except Exception as e:
            self.logger.error(f"图像增强失败: {e}")
            return image_data
    
    def get_image_info(self, image_data: bytes) -> Dict[str, Any]:
        """
        获取图像信息
        
        Args:
            image_data: 图像数据
            
        Returns:
            Dict[str, Any]: 图像信息
        """
        try:
            image = Image.open(io.BytesIO(image_data))
            
            info = {
                "format": image.format,
                "mode": image.mode,
                "size": image.size,
                "width": image.width,
                "height": image.height,
                "file_size": len(image_data),
                "has_transparency": image.mode in ('RGBA', 'LA') or 'transparency' in image.info
            }
            
            # 计算宽高比
            if image.height > 0:
                info["aspect_ratio"] = round(image.width / image.height, 2)
            
            return info
            
        except Exception as e:
            self.logger.error(f"获取图像信息失败: {e}")
            return {}
    
    def create_thumbnail(self, image_data: bytes, size: Tuple[int, int] = (256, 256)) -> bytes:
        """
        创建缩略图
        
        Args:
            image_data: 图像数据
            size: 缩略图尺寸
            
        Returns:
            bytes: 缩略图数据
        """
        try:
            image = Image.open(io.BytesIO(image_data))
            
            # 创建缩略图
            image.thumbnail(size, Image.Resampling.LANCZOS)
            
            # 保存
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=80)
            
            return output.getvalue()
            
        except Exception as e:
            self.logger.error(f"创建缩略图失败: {e}")
            return b""
    
    def detect_image_type(self, image_data: bytes) -> str:
        """
        检测图像类型
        
        Args:
            image_data: 图像数据
            
        Returns:
            str: 图像类型描述
        """
        try:
            # 使用OpenCV进行图像分析
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                return "未知"
            
            # 转换为灰度图
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # 计算图像特征
            edges = cv2.Canny(gray, 50, 150)
            edge_ratio = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
            
            # 计算颜色分布
            hist = cv2.calcHist([image], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
            color_variance = np.var(hist)
            
            # 根据特征判断图像类型
            if edge_ratio > 0.1:
                if color_variance > 1000:
                    return "复杂场景"
                else:
                    return "线条图/图表"
            else:
                if color_variance > 2000:
                    return "彩色照片"
                else:
                    return "简单图像"
                    
        except Exception as e:
            self.logger.error(f"图像类型检测失败: {e}")
            return "未知"
    
    def base64_to_bytes(self, base64_string: str) -> bytes:
        """将base64字符串转换为字节数据"""
        try:
            return base64.b64decode(base64_string)
        except Exception as e:
            self.logger.error(f"Base64解码失败: {e}")
            return b""
    
    def bytes_to_base64(self, image_data: bytes) -> str:
        """将字节数据转换为base64字符串"""
        try:
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            self.logger.error(f"Base64编码失败: {e}")
            return ""

# 创建全局图像处理器实例
image_processor = ImageProcessor()
