#!/usr/bin/env python3
"""
数据库权限测试脚本
用于验证 remote_user 的权限是否正确配置
"""

import pymysql
from pymysql.cursors import DictCursor
import hashlib
import secrets
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 数据库配置
DB_CONFIG = {
    'host': '122.51.49.45',
    'port': 3306,
    'user': 'remote_user',
    'password': 'syw231399551',
    'database': 'test0',
    'charset': 'utf8mb4',
    'cursorclass': DictCursor,
    'autocommit': True
}

def test_connection():
    """测试数据库连接"""
    print("🔍 测试数据库连接...")
    
    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 数据库连接成功！")
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"✅ 数据库版本: {version['VERSION()']}")
            
            cursor.execute("SELECT USER(), DATABASE()")
            user_info = cursor.fetchone()
            print(f"✅ 当前用户: {user_info['USER()']}")
            print(f"✅ 当前数据库: {user_info['DATABASE()']}")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

def test_table_operations():
    """测试表操作权限"""
    print("\n📋 测试表操作权限...")
    
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # 测试创建表
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS test_permissions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            test_field VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
        cursor.execute(create_table_sql)
        print("✅ 创建表权限正常")
        
        # 测试插入数据
        cursor.execute("INSERT INTO test_permissions (test_field) VALUES ('test_value')")
        print("✅ 插入数据权限正常")
        
        # 测试查询数据
        cursor.execute("SELECT * FROM test_permissions LIMIT 1")
        result = cursor.fetchone()
        print("✅ 查询数据权限正常")
        
        # 测试更新数据
        cursor.execute("UPDATE test_permissions SET test_field = 'updated_value' WHERE id = %s", (result['id'],))
        print("✅ 更新数据权限正常")
        
        # 测试删除数据
        cursor.execute("DELETE FROM test_permissions WHERE id = %s", (result['id'],))
        print("✅ 删除数据权限正常")
        
        # 清理测试表
        cursor.execute("DROP TABLE test_permissions")
        print("✅ 删除表权限正常")
        
        return True
        
    except Exception as e:
        print(f"❌ 表操作权限测试失败: {e}")
        return False
    finally:
        if connection:
            connection.close()

def test_users_table():
    """测试用户表操作"""
    print("\n👥 测试用户表操作...")
    
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # 创建用户表
        create_users_table_sql = """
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
        cursor.execute(create_users_table_sql)
        print("✅ 用户表创建成功")
        
        # 插入测试用户
        test_password = "test123"
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', test_password.encode('utf-8'), salt.encode('utf-8'), 100000).hex()
        
        insert_sql = """
        INSERT INTO users (username, password_hash, salt, role, is_active)
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(insert_sql, ('test_user', password_hash, salt, 'user', True))
        print("✅ 测试用户插入成功")
        
        # 查询用户
        cursor.execute("SELECT id, username, role FROM users WHERE username = 'test_user'")
        user = cursor.fetchone()
        if user:
            print(f"✅ 用户查询成功: {user['username']} (ID: {user['id']})")
        
        # 清理测试数据
        cursor.execute("DELETE FROM users WHERE username = 'test_user'")
        print("✅ 测试数据清理完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 用户表操作失败: {e}")
        return False
    finally:
        if connection:
            connection.close()

def main():
    """主函数"""
    print("🚀 数据库权限测试")
    print("=" * 60)
    
    # 测试连接
    if not test_connection():
        print("\n❌ 连接测试失败，请检查权限配置")
        return
    
    # 测试表操作
    if not test_table_operations():
        print("\n❌ 表操作权限不足")
        return
    
    # 测试用户表
    if not test_users_table():
        print("\n❌ 用户表操作失败")
        return
    
    print("\n" + "=" * 60)
    print("🎉 所有权限测试通过！")
    print("\n✅ remote_user 权限配置正确")
    print("✅ 可以正常创建、操作用户表")
    print("✅ MoE系统可以正常使用数据库功能")
    
    print("\n💡 下一步:")
    print("1. 重启MoE系统服务")
    print("2. 系统将自动创建用户表并插入预设用户")
    print("3. 可以使用数据库用户登录功能")

if __name__ == "__main__":
    main()

