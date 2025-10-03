#!/usr/bin/env python3
"""
数据库调试脚本
"""

import sys
import os
sys.path.append('.')

from database import db_manager
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def debug_database():
    """调试数据库"""
    print("🔍 开始调试数据库...")
    
    # 连接数据库
    if not db_manager.connect():
        print("❌ 数据库连接失败")
        return
    
    try:
        with db_manager.connection.cursor() as cursor:
            # 检查数据库
            cursor.execute("SELECT DATABASE()")
            result = cursor.fetchone()
            print(f"📊 数据库查询结果: {result}")
            if result:
                if isinstance(result, dict):
                    db_name = result.get('DATABASE()', '未知')
                else:
                    db_name = result[0] if len(result) > 0 else "未知"
            else:
                db_name = "未知"
            print(f"📊 当前数据库: {db_name}")
            
            # 检查表
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            table_names = []
            for table in tables:
                if isinstance(table, dict):
                    table_names.append(list(table.values())[0])
                else:
                    table_names.append(table[0])
            print(f"📋 数据库中的表: {table_names}")
            
            # 检查用户表结构
            cursor.execute("DESCRIBE users")
            columns = cursor.fetchall()
            print("📋 用户表结构:")
            for col in columns:
                if isinstance(col, dict):
                    print(f"  - {col['Field']}: {col['Type']} {col['Null']} {col['Key']} {col['Default']} {col['Extra']}")
                else:
                    print(f"  - {col[0]}: {col[1]} {col[2]} {col[3]} {col[4]} {col[5]}")
            
            # 检查用户数据
            cursor.execute("SELECT COUNT(*) as count FROM users")
            result = cursor.fetchone()
            if isinstance(result, dict):
                count = result['count']
            else:
                count = result[0]
            print(f"📊 用户表记录数: {count}")
            
            if count > 0:
                cursor.execute("SELECT * FROM users LIMIT 5")
                users = cursor.fetchall()
                print("👥 用户数据:")
                for user in users:
                    print(f"  - {user}")
            else:
                print("❌ 用户表为空")
                
                # 尝试插入一个测试用户
                print("🔧 尝试插入测试用户...")
                cursor.execute("""
                    INSERT INTO users (username, password_hash, salt, role, is_active)
                    VALUES ('testuser', 'testhash', 'testsalt', 'user', 1)
                """)
                print("✅ 测试用户插入成功")
                
                # 再次检查
                cursor.execute("SELECT COUNT(*) as count FROM users")
                result = cursor.fetchone()
                if isinstance(result, dict):
                    count = result['count']
                else:
                    count = result[0]
                print(f"📊 插入后用户表记录数: {count}")
                
                cursor.execute("SELECT * FROM users")
                users = cursor.fetchall()
                print("👥 插入后的用户数据:")
                for user in users:
                    print(f"  - {user}")
        
    except Exception as e:
        print(f"❌ 数据库操作失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db_manager.disconnect()

if __name__ == "__main__":
    debug_database()
