# 数据库管理员操作指南

## 🚀 快速权限授予

### 方法1：使用MySQL命令行

```bash
# 1. 以root用户连接到MySQL
mysql -u root -p

# 2. 执行权限授予命令
GRANT ALL PRIVILEGES ON test0.* TO 'remote_user'@'%';
FLUSH PRIVILEGES;

# 3. 验证权限
SHOW GRANTS FOR 'remote_user'@'%';
```

### 方法2：使用SQL脚本

```bash
# 1. 以root用户身份执行SQL脚本
mysql -u root -p < grant_permissions.sql
```

## 🔧 详细权限配置

### 创建数据库和用户表

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS test0 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 授予权限
GRANT ALL PRIVILEGES ON test0.* TO 'remote_user'@'%';

-- 刷新权限
FLUSH PRIVILEGES;
```

### 创建用户表结构

```sql
USE test0;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    salt VARCHAR(32) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

## 🔍 权限验证

### 检查用户权限

```sql
-- 查看用户权限
SHOW GRANTS FOR 'remote_user'@'%';

-- 查看数据库权限
SELECT * FROM mysql.db WHERE User='remote_user';

-- 测试连接
SELECT USER(), DATABASE();
```

### 测试应用连接

```bash
# 测试数据库连接
python -c "
import pymysql
conn = pymysql.connect(
    host='122.51.49.45',
    port=3306,
    user='remote_user',
    password='syw231399551',
    database='test0',
    charset='utf8mb4'
)
print('连接成功！')
conn.close()
"
```

## 🛡️ 安全建议

### 最小权限原则

```sql
-- 如果只需要基本操作权限，可以授予更细粒度的权限
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, DROP ON test0.* TO 'remote_user'@'%';

-- 如果需要索引操作
GRANT INDEX ON test0.* TO 'remote_user'@'%';

-- 如果需要存储过程权限
GRANT EXECUTE ON test0.* TO 'remote_user'@'%';
```

### 限制IP访问

```sql
-- 限制特定IP访问（替换为实际IP）
GRANT ALL PRIVILEGES ON test0.* TO 'remote_user'@'192.168.1.100';

-- 或者限制IP段
GRANT ALL PRIVILEGES ON test0.* TO 'remote_user'@'192.168.1.%';
```

## 🚨 故障排除

### 常见问题

1. **权限被拒绝**
   ```sql
   -- 检查用户是否存在
   SELECT User, Host FROM mysql.user WHERE User='remote_user';
   
   -- 重新创建用户（如果需要）
   CREATE USER 'remote_user'@'%' IDENTIFIED BY 'syw231399551';
   GRANT ALL PRIVILEGES ON test0.* TO 'remote_user'@'%';
   FLUSH PRIVILEGES;
   ```

2. **数据库不存在**
   ```sql
   -- 创建数据库
   CREATE DATABASE test0 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. **连接问题**
   ```bash
   # 检查MySQL服务状态
   systemctl status mysql
   
   # 检查端口是否开放
   netstat -tlnp | grep 3306
   ```

## 📋 权限撤销

### 撤销所有权限

```sql
REVOKE ALL PRIVILEGES ON test0.* FROM 'remote_user'@'%';
FLUSH PRIVILEGES;
```

### 删除用户

```sql
DROP USER 'remote_user'@'%';
FLUSH PRIVILEGES;
```

