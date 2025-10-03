"""
用户认证模块
处理用户登录、注册、会话管理等功能
"""

import logging
import secrets
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, Request
import jwt

from database import db_manager

logger = logging.getLogger(__name__)

# JWT配置
SECRET_KEY = "moe_system_secret_key_2024"  # 在生产环境中应该使用环境变量
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# HTTP Bearer认证
security = HTTPBearer()

class AuthManager:
    """认证管理器"""
    
    def __init__(self):
        self.db = db_manager
        # 预设用户账号（用于无数据库模式测试）
        self.preset_users = {
            "admin": {
                "id": 1,
                "username": "admin",
                "password": "admin123",
                "role": "administrator"
            },
            "test": {
                "id": 2,
                "username": "test",
                "password": "test123",
                "role": "user"
            },
            "demo": {
                "id": 3,
                "username": "demo",
                "password": "demo123",
                "role": "user"
            },
            "user": {
                "id": 4,
                "username": "user",
                "password": "user123",
                "role": "user"
            }
        }
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """创建访问令牌"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """验证访问令牌"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: int = payload.get("sub")
            if user_id is None:
                return None
            return {"user_id": user_id}
        except jwt.PyJWTError:
            return None
    
    def register(self, username: str, password: str) -> Dict[str, Any]:
        """用户注册"""
        # 验证输入
        if not username or len(username) < 3:
            return {
                'success': False,
                'message': '用户名至少需要3个字符'
            }
        
        if not password or len(password) < 6:
            return {
                'success': False,
                'message': '密码至少需要6个字符'
            }
        
        # 注册用户
        result = self.db.register_user(username, password)
        
        if result['success']:
            # 创建访问令牌
            access_token = self.create_access_token(
                data={"sub": result['user_id']}
            )
            result['access_token'] = access_token
            result['token_type'] = "bearer"
        
        return result
    
    def login(self, username: str, password: str, ip_address: str = None, user_agent: str = None) -> Dict[str, Any]:
        """用户登录"""
        # 验证输入
        if not username or not password:
            return {
                'success': False,
                'message': '用户名和密码不能为空'
            }
        
        # 优先使用数据库认证
        if self.db.is_connected():
            result = self.db.authenticate_user(username, password)
            
            if result['success']:
                # 记录成功登录事件
                self.db.log_security_event(
                    event_type='login',
                    username=username,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    description=f'用户 {username} 登录成功',
                    status='success'
                )
                
                # 创建访问令牌
                access_token = self.create_access_token(
                    data={"sub": str(result['user']['id'])}
                )
                result['access_token'] = access_token
                result['token_type'] = "bearer"
            else:
                # 记录失败登录事件
                self.db.log_security_event(
                    event_type='login',
                    username=username,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    description=f'用户 {username} 登录失败: {result.get("message", "未知错误")}',
                    status='failed'
                )
            
            return result
        else:
            # 数据库不可用时，回退到预设用户（无数据库模式）
            if username in self.preset_users:
                preset_user = self.preset_users[username]
                if preset_user['password'] == password:
                    # 创建访问令牌
                    access_token = self.create_access_token(
                        data={"sub": str(preset_user['id'])}
                    )
                    return {
                        'success': True,
                        'message': '登录成功',
                        'user': {
                            'id': preset_user['id'],
                            'username': preset_user['username'],
                            'role': preset_user['role']
                        },
                        'access_token': access_token,
                        'token_type': 'bearer'
                    }
                else:
                    return {
                        'success': False,
                        'message': '密码错误'
                    }
            else:
                return {
                    'success': False,
                    'message': '用户名不存在'
                }
    
    def get_current_user(self, token: str) -> Optional[Dict[str, Any]]:
        """获取当前用户信息"""
        logger.info(f"验证token: {token[:50]}...")
        token_data = self.verify_token(token)
        if token_data is None:
            logger.warning("Token验证失败")
            return None
        
        user_id = token_data.get("user_id")
        if user_id is None:
            logger.warning("Token中没有user_id")
            return None
        
        logger.info(f"从token中获取到user_id: {user_id}")
        
        # 将字符串转换为整数（如果可能）
        try:
            user_id_int = int(user_id)
            logger.info(f"转换后的user_id: {user_id_int}")
        except (ValueError, TypeError) as e:
            logger.error(f"user_id转换失败: {e}")
            return None
        
        # 优先从数据库获取用户信息
        if self.db.is_connected():
            user = self.db.get_user_by_id(user_id_int)
            if user:
                logger.info(f"从数据库获取用户信息: {user}")
                return user
            else:
                logger.warning(f"数据库中未找到用户ID: {user_id_int}")
        
        # 数据库不可用时，回退到预设用户
        for username, user_info in self.preset_users.items():
            if user_info['id'] == user_id_int:
                return {
                    'id': user_info['id'],
                    'username': user_info['username'],
                    'role': user_info['role']
                }
        
        return None
    
    def admin_login(self, username: str, password: str, ip_address: str = None, user_agent: str = None) -> Dict[str, Any]:
        """管理员登录"""
        # 验证输入
        if not username or not password:
            return {
                'success': False,
                'message': '用户名和密码不能为空'
            }
        
        # 优先使用数据库认证
        if self.db.is_connected():
            result = self.db.authenticate_user(username, password)
            
            if result['success']:
                # 检查是否为管理员
                if result['user']['role'] != 'administrator':
                    # 记录权限不足事件
                    self.db.log_security_event(
                        event_type='admin_login',
                        username=username,
                        ip_address=ip_address,
                        user_agent=user_agent,
                        description=f'用户 {username} 尝试管理员登录但权限不足',
                        status='failed'
                    )
                    return {
                        'success': False,
                        'message': '权限不足，仅限管理员访问'
                    }
                
                # 记录管理员登录成功事件
                self.db.log_security_event(
                    event_type='admin_login',
                    username=username,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    description=f'管理员 {username} 登录成功',
                    status='success'
                )
                
                # 创建访问令牌
                access_token = self.create_access_token(
                    data={"sub": str(result['user']['id'])}
                )
                result['access_token'] = access_token
                result['token_type'] = "bearer"
            else:
                # 记录管理员登录失败事件
                self.db.log_security_event(
                    event_type='admin_login',
                    username=username,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    description=f'管理员 {username} 登录失败: {result.get("message", "认证失败")}',
                    status='failed'
                )
            
            return result
        else:
            # 数据库不可用时，回退到预设用户（无数据库模式）
            if username in self.preset_users:
                preset_user = self.preset_users[username]
                if preset_user['password'] == password:
                    # 检查是否为管理员
                    if preset_user['role'] != 'administrator':
                        return {
                            'success': False,
                            'message': '权限不足，仅限管理员访问'
                        }
                    
                    # 创建访问令牌
                    access_token = self.create_access_token(
                        data={"sub": str(preset_user['id'])}
                    )
                    return {
                        'success': True,
                        'message': '管理员登录成功',
                        'user': {
                            'id': preset_user['id'],
                            'username': preset_user['username'],
                            'role': preset_user['role']
                        },
                        'access_token': access_token,
                        'token_type': 'bearer'
                    }
                else:
                    return {
                        'success': False,
                        'message': '密码错误'
                    }
            else:
                return {
                    'success': False,
                    'message': '用户名不存在'
                }
    
    def get_current_admin(self, token: str) -> Optional[Dict[str, Any]]:
        """获取当前管理员信息"""
        user = self.get_current_user(token)
        if user and user.get('role') == 'administrator':
            return user
        return None
    
    def logout(self, token: str) -> Dict[str, Any]:
        """用户登出"""
        # 在实际应用中，可以将token加入黑名单
        # 这里简单返回成功
        return {
            'success': True,
            'message': '登出成功'
        }

# 全局认证管理器实例
auth_manager = AuthManager()

# 依赖函数：获取当前用户
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前认证用户"""
    token = credentials.credentials
    user = auth_manager.get_current_user(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

# 依赖函数：可选获取当前用户（用于可选认证）
async def get_current_user_optional(request: Request):
    """可选获取当前认证用户"""
    # 首先尝试从URL参数获取token
    token = request.query_params.get("token")
    if token:
        return auth_manager.get_current_user(token)
    
    # 然后尝试从Authorization头获取
    authorization = request.headers.get("Authorization")
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        return auth_manager.get_current_user(token)
    
    return None

# 依赖函数：获取当前管理员
async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前认证管理员"""
    token = credentials.credentials
    admin = auth_manager.get_current_admin(token)
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="管理员权限不足",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return admin
