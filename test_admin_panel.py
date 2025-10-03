#!/usr/bin/env python3
"""
管理员面板功能测试脚本
"""

import sys
import os
sys.path.append('.')

from database import db_manager
from auth import auth_manager
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_connection():
    """测试数据库连接"""
    print("🔍 测试数据库连接...")
    
    # 尝试连接数据库
    if db_manager.connect():
        print("✅ 数据库连接成功")
        
        # 检查用户表是否存在
        try:
            with db_manager.connection.cursor() as cursor:
                cursor.execute("SHOW TABLES LIKE 'users'")
                if cursor.fetchone():
                    print("✅ 用户表存在")
                    
                    # 获取用户数量
                    cursor.execute("SELECT COUNT(*) FROM users")
                    user_count = cursor.fetchone()[0]
                    print(f"📊 数据库中的用户数量: {user_count}")
                    
                    # 获取用户列表
                    cursor.execute("SELECT id, username, role, created_at FROM users LIMIT 5")
                    users = cursor.fetchall()
                    print("👥 用户列表:")
                    for user in users:
                        print(f"  - ID: {user[0]}, 用户名: {user[1]}, 角色: {user[2]}, 创建时间: {user[3]}")
                    
                else:
                    print("❌ 用户表不存在")
        except Exception as e:
            print(f"❌ 数据库查询失败: {e}")
    else:
        print("❌ 数据库连接失败")

def test_user_stats():
    """测试用户统计功能"""
    print("\n📈 测试用户统计功能...")
    
    try:
        stats = db_manager.get_user_stats()
        print(f"📊 用户统计: {stats}")
    except Exception as e:
        print(f"❌ 获取用户统计失败: {e}")

def test_get_all_users():
    """测试获取所有用户功能"""
    print("\n👥 测试获取所有用户功能...")
    
    try:
        users = db_manager.get_all_users()
        print(f"📋 获取到 {len(users)} 个用户:")
        for user in users:
            print(f"  - {user}")
    except Exception as e:
        print(f"❌ 获取用户列表失败: {e}")

def test_preset_users():
    """测试预设用户"""
    print("\n🔧 测试预设用户...")
    
    print(f"📋 预设用户数量: {len(auth_manager.preset_users)}")
    for username, user_info in auth_manager.preset_users.items():
        print(f"  - 用户名: {username}, 角色: {user_info['role']}")

def main():
    """主测试函数"""
    print("🚀 开始测试管理员面板功能...\n")
    
    test_database_connection()
    test_user_stats()
    test_get_all_users()
    test_preset_users()
    
    print("\n✅ 测试完成")

if __name__ == "__main__":
    main()
