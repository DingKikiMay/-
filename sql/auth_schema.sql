-- 用户认证和角色管理
-- 在cafeteria-v2.sql基础上添加认证相关字段

-- 修改users表，添加用户名、密码、角色字段
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS username VARCHAR(50) UNIQUE,
ADD COLUMN IF NOT EXISTS password VARCHAR(255) NOT NULL DEFAULT '',
ADD COLUMN IF NOT EXISTS role VARCHAR(20) NOT NULL DEFAULT 'student' CHECK (role IN ('admin', 'student'));

-- 如果username为空，使用uname作为username
UPDATE users SET username = uname WHERE username IS NULL;

-- 创建索引提高登录查询性能
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- 创建默认管理员账号（密码：admin123，实际应该使用哈希）
-- 注意：这里使用简单的密码，生产环境应该使用bcrypt等加密
INSERT INTO users (uid, uname, username, password, role) 
VALUES 
  ('00000000-0000-0000-0000-000000000001', '管理员', 'admin', 'admin123', 'admin')
ON CONFLICT (uid) DO NOTHING;

-- 创建默认学生账号（密码：student123）
INSERT INTO users (uid, uname, username, password, role)
VALUES 
  ('00000000-0000-0000-0000-000000000002', '学生', 'student', 'student123', 'student')
ON CONFLICT (uid) DO NOTHING;

