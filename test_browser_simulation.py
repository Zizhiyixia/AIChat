#!/usr/bin/env python3
"""
模拟浏览器访问管理员面板
"""

import requests
import json

def simulate_browser_access():
    """模拟浏览器访问管理员面板"""
    print("🌐 模拟浏览器访问管理员面板...")
    
    # 1. 访问管理员登录页面
    print("\n1. 访问管理员登录页面...")
    try:
        response = requests.get("http://localhost:8000/admin/login")
        print(f"登录页面状态: {response.status_code}")
        if response.status_code == 200:
            print("✅ 登录页面可访问")
        else:
            print("❌ 登录页面不可访问")
    except Exception as e:
        print(f"❌ 访问登录页面失败: {e}")
    
    # 2. 管理员登录获取token
    print("\n2. 管理员登录获取token...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post("http://localhost:8000/api/auth/admin/login", json=login_data)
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
    
    # 3. 访问管理员面板页面
    print("\n3. 访问管理员面板页面...")
    try:
        response = requests.get("http://localhost:8000/admin/dashboard")
        print(f"管理员面板页面状态: {response.status_code}")
        if response.status_code == 200:
            print("✅ 管理员面板页面可访问")
            # 检查页面内容
            content = response.text
            if "totalUsers" in content:
                print("✅ 页面包含统计数据元素")
            else:
                print("❌ 页面缺少统计数据元素")
            
            if "loadDashboardData" in content:
                print("✅ 页面包含数据加载函数")
            else:
                print("❌ 页面缺少数据加载函数")
        else:
            print("❌ 管理员面板页面不可访问")
    except Exception as e:
        print(f"❌ 访问管理员面板页面失败: {e}")
    
    # 4. 测试带token的API调用
    print("\n4. 测试带token的API调用...")
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试统计数据API
    try:
        response = requests.get("http://localhost:8000/api/admin/stats", headers=headers)
        print(f"统计数据API状态: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                data = result.get("data", {})
                print("✅ 统计数据API正常:")
                print(f"  - 总用户数: {data.get('total_users', 0)}")
                print(f"  - 活跃用户: {data.get('active_users', 0)}")
                print(f"  - 管理员数: {data.get('admin_count', 0)}")
                print(f"  - 普通用户: {data.get('user_count', 0)}")
            else:
                print(f"❌ 统计数据API失败: {result.get('message')}")
        else:
            print(f"❌ 统计数据API请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 统计数据API异常: {e}")
    
    # 测试管理员身份验证API
    try:
        response = requests.get("http://localhost:8000/api/auth/admin/me", headers=headers)
        print(f"管理员身份验证API状态: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                user = result.get("user", {})
                print("✅ 管理员身份验证API正常:")
                print(f"  - 用户名: {user.get('username', '未知')}")
                print(f"  - 角色: {user.get('role', '未知')}")
            else:
                print(f"❌ 管理员身份验证API失败: {result.get('message')}")
        else:
            print(f"❌ 管理员身份验证API请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 管理员身份验证API异常: {e}")

if __name__ == "__main__":
    simulate_browser_access()
