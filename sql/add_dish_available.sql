-- 为dishes表添加available字段，支持菜品上架/下架功能
-- 执行时间：在cafeteria-v2.sql之后执行

-- 添加available字段，默认为true（已上架）
ALTER TABLE dishes ADD COLUMN IF NOT EXISTS available BOOLEAN NOT NULL DEFAULT true;

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_dishes_available ON dishes(available);

-- 更新现有菜品，默认全部上架
UPDATE dishes SET available = true WHERE available IS NULL;

