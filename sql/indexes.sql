-- 索引优化
-- 作用：加速数据库查询
-- 原理：在特定列上创建索引，数据库可以快速定位数据，而不需要全表扫描

-- 索引创建原则：
-- 1. 在经常用于WHERE条件的列上创建索引
-- 2. 在经常用于JOIN的列上创建索引（外键）
-- 3. 在经常用于ORDER BY的列上创建索引
-- 4. 注意：索引会占用存储空间，并可能降低INSERT/UPDATE性能

-- 外键索引（通常数据库会自动创建，但明确列出）
CREATE INDEX IF NOT EXISTS idx_orders_uid ON orders(uid);
CREATE INDEX IF NOT EXISTS idx_orders_dishes_oid ON orders_dishes(oid);
CREATE INDEX IF NOT EXISTS idx_orders_dishes_did ON orders_dishes(did);
CREATE INDEX IF NOT EXISTS idx_dishes_ingredients_did ON dishes_ingredients(did);
CREATE INDEX IF NOT EXISTS idx_dishes_ingredients_iid ON dishes_ingredients(iid);
CREATE INDEX IF NOT EXISTS idx_preparations_iid ON preparations(iid);

-- 日期索引（用于按日期查询订单）
CREATE INDEX IF NOT EXISTS idx_orders_odate ON orders(odate);

-- 状态索引（用于按状态查询订单）
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);

-- 复合索引（用于组合查询）
-- 例如：查询某用户在某日期的订单
CREATE INDEX IF NOT EXISTS idx_orders_uid_date ON orders(uid, odate);

-- 备料表日期索引
CREATE INDEX IF NOT EXISTS idx_preparations_pdate ON preparations(pdate);

-- 注意：UUID类型的主键通常已经有索引（PRIMARY KEY自动创建索引）
-- 但如果使用UUID作为外键，建议创建索引以提高JOIN性能

