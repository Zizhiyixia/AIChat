#!/usr/bin/env python3
"""
测试管理员面板API
"""

import requests
import json

def test_admin_login():
    """测试管理员登录"""
    print("🔐 测试管理员登录...")
    
    url = "http://localhost:8000/api/auth/admin/login"
    data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"登录响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ 管理员登录成功")
                return result.get("access_token")
            else:
                print(f"❌ 登录失败: {result.get('message')}")
        else:
            print(f"❌ 登录请求失败: {response.text}")
    except Exception as e:
        print(f"❌ 登录测试失败: {e}")
    
    return None

def test_admin_stats(token):
    """测试管理员统计数据"""
    print("\n📊 测试管理员统计数据...")
    
    url = "http://localhost:8000/api/admin/stats"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(url, headers=headers)
        print(f"统计数据响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                data = result.get("data", {})
                print("✅ 统计数据获取成功:")
                print(f"  - 总用户数: {data.get('total_users', 0)}")
                print(f"  - 活跃用户: {data.get('active_users', 0)}")
                print(f"  - 管理员数: {data.get('admin_count', 0)}")
                print(f"  - 普通用户: {data.get('user_count', 0)}")
            else:
                print(f"❌ 统计数据获取失败: {result.get('message')}")
        else:
            print(f"❌ 统计数据请求失败: {response.text}")
    except Exception as e:
        print(f"❌ 统计数据测试失败: {e}")

def test_admin_users(token):
    """测试用户管理API"""
    print("\n👥 测试用户管理API...")
    
    url = "http://localhost:8000/api/admin/users"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(url, headers=headers)
        print(f"用户列表响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                users = result.get("data", [])
                print(f"✅ 用户列表获取成功，共 {len(users)} 个用户:")
                for user in users[:5]:  # 只显示前5个用户
                    print(f"  - {user['username']} ({user['role']})")
                if len(users) > 5:
                    print(f"  ... 还有 {len(users) - 5} 个用户")
            else:
                print(f"❌ 用户列表获取失败: {result.get('message')}")
        else:
            print(f"❌ 用户列表请求失败: {response.text}")
    except Exception as e:
        print(f"❌ 用户列表测试失败: {e}")

def test_admin_activity(token):
    """测试活动日志API"""
    print("\n📝 测试活动日志API...")
    
    url = "http://localhost:8000/api/admin/activity"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(url, headers=headers)
        print(f"活动日志响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                activities = result.get("data", [])
                print(f"✅ 活动日志获取成功，共 {len(activities)} 条记录:")
                for activity in activities:
                    print(f"  - {activity['description']} ({activity['timestamp']})")
            else:
                print(f"❌ 活动日志获取失败: {result.get('message')}")
        else:
            print(f"❌ 活动日志请求失败: {response.text}")
    except Exception as e:
        print(f"❌ 活动日志测试失败: {e}")

def main():
    """主测试函数"""
    print("🚀 开始测试管理员面板API...\n")
    
    # 测试管理员登录
    token = test_admin_login()
    
    if token:
        # 测试各种API
        test_admin_stats(token)
        test_admin_users(token)
        test_admin_activity(token)
        
        print("\n✅ 所有API测试完成")
    else:
        print("\n❌ 无法获取管理员token，跳过其他测试")

if __name__ == "__main__":
    main()
