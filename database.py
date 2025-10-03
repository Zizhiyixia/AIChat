"""
数据库连接和操作模块
连接到云服务器MySQL数据库，处理用户认证相关操作
"""

import logging
import hashlib
import secrets
from typing import Optional, Dict, Any
import pymysql
from pymysql.cursors import DictCursor

logger = logging.getLogger(__name__)

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self):
        self.connection_config = {
            'host': '122.51.49.45',
            'port': 3306,
            'user': 'remote_user',
            'password': 'syw231399551',  # 已配置数据库密码
            # 'database': 'test0',  # 暂时移除数据库名，先测试连接
            'charset': 'utf8mb4',
            'cursorclass': DictCursor,
            'autocommit': True
        }
        self.connection = None
    
    def connect(self, password: str = None) -> bool:
        """连接到数据库"""
        try:
            if password:
                self.connection_config['password'] = password
            self.connection = pymysql.connect(**self.connection_config)
            logger.info("数据库连接成功")
            
            # 选择数据库
            with self.connection.cursor() as cursor:
                cursor.execute("USE test0")
                logger.info("切换到数据库 test0")
            
            return True
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            return False
    
    def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("数据库连接已断开")
    
    def is_connected(self) -> bool:
        """检查数据库连接状态"""
        try:
            if self.connection:
                self.connection.ping(reconnect=True)
                return True
            return False
        except:
            return False
    
    def create_users_table(self) -> bool:
        """创建用户表"""
        try:
            with self.connection.cursor() as cursor:
                # 先尝试创建数据库
                try:
                    cursor.execute("CREATE DATABASE IF NOT EXISTS test0")
                    logger.info("数据库 test0 创建成功")
                except Exception as e:
                    logger.warning(f"创建数据库失败: {e}")
                
                # 选择数据库
                cursor.execute("USE test0")
                logger.info("切换到数据库 test0")
                
                # 创建用户表
                create_table_sql = """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    salt VARCHAR(32) NOT NULL,
                    role VARCHAR(20) DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP NULL,
                    is_active BOOLEAN DEFAULT TRUE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_table_sql)
                logger.info("用户表创建成功")
                
                # 创建安全日志表
                security_logs_sql = """
                CREATE TABLE IF NOT EXISTS security_logs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    event_type VARCHAR(50) NOT NULL,
                    username VARCHAR(50),
                    ip_address VARCHAR(45),
                    user_agent TEXT,
                    description TEXT,
                    status VARCHAR(20) DEFAULT 'success',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_event_type (event_type),
                    INDEX idx_username (username),
                    INDEX idx_created_at (created_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(security_logs_sql)
                logger.info("安全日志表创建成功")
                
                return True
        except Exception as e:
            logger.error(f"创建用户表失败: {e}")
            return False
    
    def hash_password(self, password: str, salt: str = None) -> tuple:
        """生成密码哈希"""
        if salt is None:
            salt = secrets.token_hex(16)
        
        # 使用PBKDF2进行密码哈希
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # 迭代次数
        )
        return password_hash.hex(), salt
    
    def verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """验证密码"""
        password_hash, _ = self.hash_password(password, salt)
        return password_hash == stored_hash
    
    def register_user(self, username: str, password: str, role: str = 'user') -> Dict[str, Any]:
        """注册新用户"""
        try:
            # 检查用户名是否已存在
            if self.get_user_by_username(username):
                return {
                    'success': False,
                    'message': '用户名已存在'
                }
            
            # 生成密码哈希
            password_hash, salt = self.hash_password(password)
            
            with self.connection.cursor() as cursor:
                insert_sql = """
                INSERT INTO users (username, password_hash, salt, role)
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(insert_sql, (username, password_hash, salt, role))
                
                return {
                    'success': True,
                    'message': '注册成功',
                    'user_id': cursor.lastrowid
                }
                
        except Exception as e:
            logger.error(f"用户注册失败: {e}")
            return {
                'success': False,
                'message': f'注册失败: {str(e)}'
            }
    
    def authenticate_user(self, username: str, password: str) -> Dict[str, Any]:
        """用户认证"""
        try:
            user = self.get_user_by_username(username)
            if not user:
                return {
                    'success': False,
                    'message': '用户名或密码错误'
                }
            
            if not user['is_active']:
                return {
                    'success': False,
                    'message': '账户已被禁用'
                }
            
            # 验证密码
            if not self.verify_password(password, user['password_hash'], user['salt']):
                return {
                    'success': False,
                    'message': '用户名或密码错误'
                }
            
            # 更新最后登录时间
            self.update_last_login(user['id'])
            
            return {
                'success': True,
                'message': '登录成功',
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role'],
                    'created_at': str(user['created_at']) if user['created_at'] else None
                }
            }
            
        except Exception as e:
            logger.error(f"用户认证失败: {e}")
            return {
                'success': False,
                'message': f'认证失败: {str(e)}'
            }
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """根据用户名获取用户信息"""
        try:
            with self.connection.cursor() as cursor:
                select_sql = """
                SELECT id, username, password_hash, salt, role, created_at, last_login, is_active
                FROM users WHERE username = %s
                """
                cursor.execute(select_sql, (username,))
                return cursor.fetchone()
        except Exception as e:
            logger.error(f"获取用户信息失败: {e}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """根据用户ID获取用户信息"""
        try:
            with self.connection.cursor() as cursor:
                select_sql = """
                SELECT id, username, role, created_at, last_login, is_active
                FROM users WHERE id = %s
                """
                cursor.execute(select_sql, (user_id,))
                user = cursor.fetchone()
                
                if user:
                    # 转换datetime对象为字符串
                    if user.get('created_at'):
                        user['created_at'] = str(user['created_at'])
                    if user.get('last_login'):
                        user['last_login'] = str(user['last_login'])
                
                return user
        except Exception as e:
            logger.error(f"获取用户信息失败: {e}")
            return None
    
    def update_last_login(self, user_id: int) -> bool:
        """更新最后登录时间"""
        try:
            with self.connection.cursor() as cursor:
                update_sql = """
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s
                """
                cursor.execute(update_sql, (user_id,))
                return True
        except Exception as e:
            logger.error(f"更新登录时间失败: {e}")
            return False
    
    def initialize_preset_users(self) -> bool:
        """初始化预设用户到数据库"""
        try:
            preset_users = {
                "admin": {"password": "admin123", "role": "administrator"},
                "test": {"password": "test123", "role": "user"},
                "demo": {"password": "demo123", "role": "user"},
                "user": {"password": "user123", "role": "user"}
            }
            
            with self.connection.cursor() as cursor:
                for username, user_info in preset_users.items():
                    # 检查用户是否已存在
                    existing_user = self.get_user_by_username(username)
                    if not existing_user:
                        # 注册新用户
                        result = self.register_user(username, user_info["password"], user_info["role"])
                        if result['success']:
                            logger.info(f"预设用户 {username} 初始化成功")
                        else:
                            logger.warning(f"预设用户 {username} 初始化失败: {result['message']}")
                    else:
                        logger.info(f"预设用户 {username} 已存在，跳过初始化")
            
            return True
        except Exception as e:
            logger.error(f"初始化预设用户失败: {e}")
            return False
    
    def get_all_users(self) -> list:
        """获取所有用户列表"""
        try:
            if not self.is_connected():
                logger.warning("数据库未连接，无法获取用户列表")
                return []
            
            with self.connection.cursor() as cursor:
                # 检查用户表是否存在
                cursor.execute("SHOW TABLES LIKE 'users'")
                if not cursor.fetchone():
                    logger.warning("用户表不存在")
                    return []
                
                select_sql = """
                SELECT id, username, role, created_at, last_login, is_active
                FROM users
                ORDER BY created_at DESC
                """
                cursor.execute(select_sql)
                users = cursor.fetchall()
                
                user_list = []
                for user in users:
                    try:
                        if isinstance(user, dict):
                            # DictCursor返回字典格式
                            user_list.append({
                                "id": user["id"],
                                "username": user["username"],
                                "role": user["role"],
                                "created_at": user["created_at"].isoformat() if user["created_at"] else None,
                                "last_login": user["last_login"].isoformat() if user["last_login"] else None,
                                "is_active": bool(user["is_active"])
                            })
                        else:
                            # 普通cursor返回元组格式
                            user_list.append({
                                "id": user[0],
                                "username": user[1],
                                "role": user[2],
                                "created_at": user[3].isoformat() if user[3] else None,
                                "last_login": user[4].isoformat() if user[4] else None,
                                "is_active": bool(user[5])
                            })
                    except Exception as e:
                        logger.error(f"处理用户数据失败: {e}, 用户数据: {user}")
                        continue
                
                logger.info(f"从数据库获取到 {len(user_list)} 个用户")
                return user_list
        except Exception as e:
            logger.error(f"获取用户列表失败: {e}")
            return []
    
    def update_user(self, user_id: int, username: str = None, password: str = None, role: str = None, is_active: bool = None) -> Dict[str, Any]:
        """更新用户信息"""
        try:
            with self.connection.cursor() as cursor:
                # 构建更新SQL
                update_fields = []
                update_values = []
                
                if username is not None:
                    # 检查用户名是否已存在
                    existing_user = self.get_user_by_username(username)
                    if existing_user and existing_user['id'] != user_id:
                        return {
                            'success': False,
                            'message': '用户名已存在'
                        }
                    update_fields.append("username = %s")
                    update_values.append(username)
                
                if password is not None:
                    # 生成新的盐和密码哈希
                    import secrets
                    import hashlib
                    salt = secrets.token_hex(16)
                    password_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000).hex()
                    
                    update_fields.append("password_hash = %s")
                    update_fields.append("salt = %s")
                    update_values.append(password_hash)
                    update_values.append(salt)
                
                if role is not None:
                    update_fields.append("role = %s")
                    update_values.append(role)
                
                if is_active is not None:
                    update_fields.append("is_active = %s")
                    update_values.append(is_active)
                
                if not update_fields:
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }
                
                update_values.append(user_id)
                update_sql = f"""
                UPDATE users 
                SET {', '.join(update_fields)}
                WHERE id = %s
                """
                cursor.execute(update_sql, update_values)
                
                return {
                    'success': True,
                    'message': '用户更新成功'
                }
                
        except Exception as e:
            logger.error(f"更新用户失败: {e}")
            return {
                'success': False,
                'message': f'更新用户失败: {str(e)}'
            }
    
    def delete_user(self, user_id: int) -> Dict[str, Any]:
        """删除用户"""
        try:
            with self.connection.cursor() as cursor:
                delete_sql = "DELETE FROM users WHERE id = %s"
                cursor.execute(delete_sql, (user_id,))
                
                if cursor.rowcount > 0:
                    return {
                        'success': True,
                        'message': '用户删除成功'
                    }
                else:
                    return {
                        'success': False,
                        'message': '用户不存在'
                    }
                
        except Exception as e:
            logger.error(f"删除用户失败: {e}")
            return {
                'success': False,
                'message': f'删除用户失败: {str(e)}'
            }
    
    def get_user_stats(self) -> Dict[str, Any]:
        """获取用户统计信息"""
        try:
            if not self.is_connected():
                logger.warning("数据库未连接，无法获取用户统计")
                return {
                    'total_users': 0,
                    'active_users': 0,
                    'admin_count': 0,
                    'user_count': 0
                }
            
            with self.connection.cursor() as cursor:
                # 检查用户表是否存在
                cursor.execute("SHOW TABLES LIKE 'users'")
                if not cursor.fetchone():
                    logger.warning("用户表不存在")
                    return {
                        'total_users': 0,
                        'active_users': 0,
                        'admin_count': 0,
                        'user_count': 0
                    }
                
                # 总用户数
                cursor.execute("SELECT COUNT(*) as count FROM users")
                result = cursor.fetchone()
                total_users = result["count"] if isinstance(result, dict) else result[0]
                
                # 活跃用户数（最近30天登录过）
                cursor.execute("""
                    SELECT COUNT(*) as count FROM users 
                    WHERE last_login >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                """)
                result = cursor.fetchone()
                active_users = result["count"] if isinstance(result, dict) else result[0]
                
                # 管理员数量
                cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'administrator'")
                result = cursor.fetchone()
                admin_count = result["count"] if isinstance(result, dict) else result[0]
                
                # 普通用户数量
                cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'user'")
                result = cursor.fetchone()
                user_count = result["count"] if isinstance(result, dict) else result[0]
                
                logger.info(f"用户统计: 总数={total_users}, 活跃={active_users}, 管理员={admin_count}, 用户={user_count}")
                
            return {
                'total_users': total_users,
                'active_users': active_users,
                'admin_count': admin_count,
                'user_count': user_count
            }
        except Exception as e:
            logger.error(f"获取用户统计失败: {e}")
            return {
                'total_users': 0,
                'active_users': 0,
                'admin_count': 0,
                'user_count': 0
            }
    
    def log_security_event(self, event_type: str, username: str = None, ip_address: str = None, 
                          user_agent: str = None, description: str = None, status: str = 'success') -> bool:
        """记录安全事件"""
        try:
            if not self.is_connected():
                logger.warning("数据库未连接，无法记录安全事件")
                return False
            
            with self.connection.cursor() as cursor:
                insert_sql = """
                INSERT INTO security_logs (event_type, username, ip_address, user_agent, description, status)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(insert_sql, (event_type, username, ip_address, user_agent, description, status))
                logger.info(f"安全事件记录成功: {event_type} - {username}")
                return True
        except Exception as e:
            logger.error(f"记录安全事件失败: {e}")
            return False
    
    def get_security_logs(self, limit: int = 100) -> list:
        """获取安全日志"""
        try:
            if not self.is_connected():
                logger.warning("数据库未连接，无法获取安全日志")
                return []
            
            with self.connection.cursor() as cursor:
                # 检查安全日志表是否存在
                cursor.execute("SHOW TABLES LIKE 'security_logs'")
                if not cursor.fetchone():
                    logger.warning("安全日志表不存在")
                    return []
                
                select_sql = """
                SELECT id, event_type, username, ip_address, user_agent, description, status, created_at
                FROM security_logs
                ORDER BY created_at DESC
                LIMIT %s
                """
                cursor.execute(select_sql, (limit,))
                logs = cursor.fetchall()
                
                log_list = []
                for log in logs:
                    if isinstance(log, dict):
                        # DictCursor返回字典格式
                        log_list.append({
                            "id": log["id"],
                            "type": log["event_type"],
                            "user": log["username"],
                            "ip": log["ip_address"],
                            "description": log["description"],
                            "timestamp": log["created_at"].isoformat() if log["created_at"] else None,
                            "status": log["status"]
                        })
                    else:
                        # 普通cursor返回元组格式
                        log_list.append({
                            "id": log[0],
                            "type": log[1],
                            "user": log[2],
                            "ip": log[3],
                            "description": log[5],
                            "timestamp": log[7].isoformat() if log[7] else None,
                            "status": log[6]
                        })
                
                logger.info(f"从数据库获取到 {len(log_list)} 条安全日志")
                return log_list
        except Exception as e:
            logger.error(f"获取安全日志失败: {e}")
            return []
    
    def get_security_stats(self) -> Dict[str, Any]:
        """获取安全统计信息"""
        try:
            if not self.is_connected():
                logger.warning("数据库未连接，无法获取安全统计")
                return {
                    'total_logins': 0,
                    'failed_logins': 0,
                    'blocked_ips': 0,
                    'security_events': 0,
                    'last_24h_logins': 0,
                    'last_24h_failed': 0
                }
            
            with self.connection.cursor() as cursor:
                # 检查安全日志表是否存在
                cursor.execute("SHOW TABLES LIKE 'security_logs'")
                if not cursor.fetchone():
                    logger.warning("安全日志表不存在")
                    return {
                        'total_logins': 0,
                        'failed_logins': 0,
                        'blocked_ips': 0,
                        'security_events': 0,
                        'last_24h_logins': 0,
                        'last_24h_failed': 0
                    }
                
                # 总登录次数
                cursor.execute("SELECT COUNT(*) as count FROM security_logs WHERE event_type = 'login' AND status = 'success'")
                result = cursor.fetchone()
                total_logins = result["count"] if isinstance(result, dict) else result[0]
                
                # 失败登录次数
                cursor.execute("SELECT COUNT(*) as count FROM security_logs WHERE event_type = 'login' AND status = 'failed'")
                result = cursor.fetchone()
                failed_logins = result["count"] if isinstance(result, dict) else result[0]
                
                # 最近24小时登录次数
                cursor.execute("""
                    SELECT COUNT(*) as count FROM security_logs 
                    WHERE event_type = 'login' AND status = 'success' 
                    AND created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                """)
                result = cursor.fetchone()
                last_24h_logins = result["count"] if isinstance(result, dict) else result[0]
                
                # 最近24小时失败登录次数
                cursor.execute("""
                    SELECT COUNT(*) as count FROM security_logs 
                    WHERE event_type = 'login' AND status = 'failed' 
                    AND created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                """)
                result = cursor.fetchone()
                last_24h_failed = result["count"] if isinstance(result, dict) else result[0]
                
                # 总安全事件数
                cursor.execute("SELECT COUNT(*) as count FROM security_logs")
                result = cursor.fetchone()
                security_events = result["count"] if isinstance(result, dict) else result[0]
                
                # 被阻止的IP数（简化统计）
                cursor.execute("SELECT COUNT(DISTINCT ip_address) as count FROM security_logs WHERE status = 'failed'")
                result = cursor.fetchone()
                blocked_ips = result["count"] if isinstance(result, dict) else result[0]
                
                logger.info(f"安全统计: 总登录={total_logins}, 失败={failed_logins}, 24h登录={last_24h_logins}")
                
                return {
                    'total_logins': total_logins,
                    'failed_logins': failed_logins,
                    'blocked_ips': blocked_ips,
                    'security_events': security_events,
                    'last_24h_logins': last_24h_logins,
                    'last_24h_failed': last_24h_failed
                }
        except Exception as e:
            logger.error(f"获取安全统计失败: {e}")
            return {
                'total_logins': 0,
                'failed_logins': 0,
                'blocked_ips': 0,
                'security_events': 0,
                'last_24h_logins': 0,
                'last_24h_failed': 0
            }

# 全局数据库管理器实例
db_manager = DatabaseManager()
