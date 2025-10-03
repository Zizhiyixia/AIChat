#!/usr/bin/env python3
"""
测试安全日志功能
"""

import sys
import os
sys.path.append('.')

from database import db_manager
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_security_logs():
    """测试安全日志功能"""
    print("🔒 测试安全日志功能...")
    
    # 连接数据库
    if not db_manager.connect():
        print("❌ 数据库连接失败")
        return False
    
    try:
        # 1. 测试记录安全事件
        print("\n1. 测试记录安全事件...")
        
        # 记录一些测试事件
        events = [
            ("login", "admin", "127.0.0.1", "Mozilla/5.0", "管理员登录成功", "success"),
            ("login", "test", "192.168.1.100", "Mozilla/5.0", "用户登录成功", "success"),
            ("login", "hacker", "192.168.1.200", "Mozilla/5.0", "登录失败 - 密码错误", "failed"),
            ("admin_login", "admin", "127.0.0.1", "Mozilla/5.0", "管理员登录成功", "success"),
            ("user_created", "admin", "127.0.0.1", "Mozilla/5.0", "创建新用户: newuser", "success"),
        ]
        
        for event_type, username, ip, user_agent, description, status in events:
            success = db_manager.log_security_event(
                event_type=event_type,
                username=username,
                ip_address=ip,
                user_agent=user_agent,
                description=description,
                status=status
            )
            if success:
                print(f"✅ 记录事件成功: {event_type} - {username}")
            else:
                print(f"❌ 记录事件失败: {event_type} - {username}")
        
        # 2. 测试获取安全日志
        print("\n2. 测试获取安全日志...")
        logs = db_manager.get_security_logs(limit=10)
        print(f"📋 获取到 {len(logs)} 条安全日志:")
        for log in logs:
            print(f"  - ID: {log['id']}, 类型: {log['type']}, 用户: {log['user']}, 状态: {log['status']}")
            print(f"    描述: {log['description']}")
            print(f"    时间: {log['timestamp']}")
            print()
        
        # 3. 测试获取安全统计
        print("\n3. 测试获取安全统计...")
        stats = db_manager.get_security_stats()
        print("📊 安全统计信息:")
        print(f"  - 总登录次数: {stats['total_logins']}")
        print(f"  - 失败登录次数: {stats['failed_logins']}")
        print(f"  - 被阻止IP数: {stats['blocked_ips']}")
        print(f"  - 总安全事件数: {stats['security_events']}")
        print(f"  - 最近24小时登录: {stats['last_24h_logins']}")
        print(f"  - 最近24小时失败: {stats['last_24h_failed']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    finally:
        db_manager.disconnect()

if __name__ == "__main__":
    success = test_security_logs()
    if success:
        print("\n✅ 安全日志功能测试完成")
    else:
        print("\n❌ 安全日志功能测试失败")
