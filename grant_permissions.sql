-- MoE智能问答系统 - 数据库权限配置脚本
-- 为 remote_user 授予必要权限

-- 1. 首先连接到MySQL服务器（以root用户身份）
-- mysql -u root -p

-- 2. 查看当前用户权限
SHOW GRANTS FOR 'remote_user'@'%';

-- 3. 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS test0 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 4. 授予 remote_user 对 test0 数据库的完整权限
GRANT ALL PRIVILEGES ON test0.* TO 'remote_user'@'%';

-- 5. 如果需要创建表的权限，也可以授予全局权限（谨慎使用）
-- GRANT CREATE ON *.* TO 'remote_user'@'%';

-- 6. 刷新权限表
FLUSH PRIVILEGES;

-- 7. 验证权限设置
SHOW GRANTS FOR 'remote_user'@'%';

-- 8. 测试连接（可选）
-- SELECT USER(), DATABASE();

-- 9. 如果需要撤销权限（紧急情况下使用）
-- REVOKE ALL PRIVILEGES ON test0.* FROM 'remote_user'@'%';
-- FLUSH PRIVILEGES;

