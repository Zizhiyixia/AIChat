#!/usr/bin/env python3
"""
测试管理员安全API
"""

import requests
import json

def test_admin_security_api():
    """测试管理员安全API"""
    print("🔒 测试管理员安全API...")
    
    # 1. 管理员登录
    print("\n1. 管理员登录...")
    login_url = "http://localhost:8000/api/auth/admin/login"
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(login_url, json=login_data)
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                token = result.get("access_token")
                print(f"✅ 管理员登录成功，Token: {token[:20]}...")
            else:
                print(f"❌ 管理员登录失败: {result.get('message')}")
                return
        else:
            print(f"❌ 管理员登录请求失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 管理员登录异常: {e}")
        return
    
    # 2. 测试安全日志API
    print("\n2. 测试安全日志API...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get("http://localhost:8000/api/admin/security/logs", headers=headers)
        print(f"安全日志API响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                logs = result.get("data", [])
                print(f"✅ 安全日志获取成功，共 {len(logs)} 条记录:")
                for log in logs[:5]:  # 只显示前5条
                    print(f"  - {log['type']}: {log['description']} ({log['status']})")
                    print(f"    用户: {log['user']}, IP: {log['ip']}, 时间: {log['timestamp']}")
                if len(logs) > 5:
                    print(f"  ... 还有 {len(logs) - 5} 条记录")
            else:
                print(f"❌ 安全日志获取失败: {result.get('message')}")
        else:
            print(f"❌ 安全日志API请求失败: {response.status_code}")
            print(f"错误内容: {response.text}")
    except Exception as e:
        print(f"❌ 安全日志API异常: {e}")
    
    # 3. 测试安全统计API
    print("\n3. 测试安全统计API...")
    
    try:
        response = requests.get("http://localhost:8000/api/admin/security/stats", headers=headers)
        print(f"安全统计API响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                stats = result.get("data", {})
                print("✅ 安全统计获取成功:")
                print(f"  - 总登录次数: {stats.get('total_logins', 0)}")
                print(f"  - 失败登录次数: {stats.get('failed_logins', 0)}")
                print(f"  - 被阻止IP数: {stats.get('blocked_ips', 0)}")
                print(f"  - 总安全事件数: {stats.get('security_events', 0)}")
                print(f"  - 最近24小时登录: {stats.get('last_24h_logins', 0)}")
                print(f"  - 最近24小时失败: {stats.get('last_24h_failed', 0)}")
            else:
                print(f"❌ 安全统计获取失败: {result.get('message')}")
        else:
            print(f"❌ 安全统计API请求失败: {response.status_code}")
            print(f"错误内容: {response.text}")
    except Exception as e:
        print(f"❌ 安全统计API异常: {e}")
    
    # 4. 测试失败登录（记录安全事件）
    print("\n4. 测试失败登录记录...")
    
    try:
        failed_login_data = {
            "username": "admin",
            "password": "wrongpassword"
        }
        response = requests.post(login_url, json=failed_login_data)
        print(f"失败登录响应状态: {response.status_code}")
        
        if response.status_code == 401:
            print("✅ 失败登录被正确拒绝")
        else:
            print("❌ 失败登录应该被拒绝")
    except Exception as e:
        print(f"❌ 失败登录测试异常: {e}")

if __name__ == "__main__":
    test_admin_security_api()
