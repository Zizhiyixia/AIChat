#!/usr/bin/env python3
"""
简单的管理员面板测试脚本
"""

import requests
import json

def test_admin_dashboard():
    """测试管理员面板数据加载"""
    print("🚀 测试管理员面板数据加载...")
    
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
                print(f"✅ 登录成功，Token: {token[:20]}...")
            else:
                print(f"❌ 登录失败: {result.get('message')}")
                return
        else:
            print(f"❌ 登录请求失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return
    
    # 2. 测试统计数据API
    print("\n2. 测试统计数据API...")
    stats_url = "http://localhost:8000/api/admin/stats"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(stats_url, headers=headers)
        print(f"响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get("success"):
                data = result.get("data", {})
                print("✅ 统计数据获取成功:")
                print(f"  - 总用户数: {data.get('total_users', 0)}")
                print(f"  - 活跃用户: {data.get('active_users', 0)}")
                print(f"  - 管理员数: {data.get('admin_count', 0)}")
                print(f"  - 普通用户: {data.get('user_count', 0)}")
                print(f"  - 系统状态: {data.get('system_status', '未知')}")
            else:
                print(f"❌ 统计数据获取失败: {result.get('message')}")
        else:
            print(f"❌ 统计数据请求失败: {response.status_code}")
            print(f"错误内容: {response.text}")
    except Exception as e:
        print(f"❌ 统计数据异常: {e}")
    
    # 3. 测试管理员身份验证API
    print("\n3. 测试管理员身份验证API...")
    me_url = "http://localhost:8000/api/auth/admin/me"
    
    try:
        response = requests.get(me_url, headers=headers)
        print(f"响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get("success"):
                user = result.get("user", {})
                print("✅ 管理员身份验证成功:")
                print(f"  - 用户名: {user.get('username', '未知')}")
                print(f"  - 角色: {user.get('role', '未知')}")
            else:
                print(f"❌ 管理员身份验证失败: {result.get('message')}")
        else:
            print(f"❌ 管理员身份验证请求失败: {response.status_code}")
            print(f"错误内容: {response.text}")
    except Exception as e:
        print(f"❌ 管理员身份验证异常: {e}")

if __name__ == "__main__":
    test_admin_dashboard()
