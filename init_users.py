#!/usr/bin/env python3
"""
初始化用户数据脚本
"""

import sys
import os
sys.path.append('.')

from database import db_manager
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_users():
    """初始化用户数据"""
    print("🚀 开始初始化用户数据...")
    
    # 连接数据库
    if not db_manager.connect():
        print("❌ 数据库连接失败")
        return False
    
    try:
        # 创建用户表
        if db_manager.create_users_table():
            print("✅ 用户表创建成功")
        else:
            print("❌ 用户表创建失败")
            return False
        
        # 初始化预设用户
        if db_manager.initialize_preset_users():
            print("✅ 预设用户初始化成功")
        else:
            print("❌ 预设用户初始化失败")
            return False
        
        # 验证用户数据
        users = db_manager.get_all_users()
        print(f"📊 数据库中的用户数量: {len(users)}")
        
        for user in users:
            print(f"  - ID: {user['id']}, 用户名: {user['username']}, 角色: {user['role']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return False
    finally:
        db_manager.disconnect()

if __name__ == "__main__":
    success = init_users()
    if success:
        print("\n✅ 用户数据初始化完成")
    else:
        print("\n❌ 用户数据初始化失败")
