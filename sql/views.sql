-- 视图示例
-- 作用：创建虚拟表，简化复杂查询
-- 原理：视图是存储的查询，可以像普通表一样使用

-- 示例1：订单详情视图（包含订单和订单项信息）
-- 已适配新版数据库结构（cafeteria-v2.sql）
CREATE OR REPLACE VIEW order_detail_view AS
SELECT 
    o.oid,
    o.uid,
    u.uname,
    o.odate,
    o.meal_slot,              -- 新版：使用meal_slot替代otime
    o.status,
    o.pickup_qr,
    o.created_at,             -- 新版：添加创建时间
    -- 新版：移除o_dno，主键改为(oid, did)复合主键
    od.did,
    d.dname,
    od.unit_price,            -- 新版：使用订单项记录的单价
    d.price AS current_price,  -- 当前菜品价格（可能已变化）
    od.qty,
    (od.unit_price * od.qty) AS item_total,  -- 新版：使用unit_price计算
    od.note
FROM orders o
JOIN users u ON o.uid = u.uid
JOIN orders_dishes od ON o.oid = od.oid
JOIN dishes d ON od.did = d.did;

-- 使用示例：
-- SELECT * FROM order_detail_view WHERE oid = '某个订单ID';

-- 示例2：菜品营养成分视图
-- 显示每个菜品的总营养成分（通过计算食材营养成分得出）
-- 已适配新版数据库结构

CREATE OR REPLACE VIEW dish_nutrition_view AS
SELECT 
    d.did,
    d.dname,
    d.price,
    COALESCE(SUM(i.energy * di.weight / 100), 0) AS total_energy,
    COALESCE(SUM(i.protein * di.weight / 100), 0) AS total_protein,
    COALESCE(SUM(i.fat * di.weight / 100), 0) AS total_fat,
    COALESCE(SUM(i.carbohydrates * di.weight / 100), 0) AS total_carbohydrates,
    COALESCE(SUM(i.sodium * di.weight / 100), 0) AS total_sodium
FROM dishes d
LEFT JOIN dishes_ingredients di ON d.did = di.did
LEFT JOIN ingredients i ON di.iid = i.iid
GROUP BY d.did, d.dname, d.price;

-- 使用示例：
-- SELECT * FROM dish_nutrition_view WHERE did = '某个菜品ID';

-- 示例3：用户订单统计视图
-- 显示每个用户的订单数量、总消费等统计信息
-- 已适配新版数据库结构（使用unit_price）

CREATE OR REPLACE VIEW user_order_stats_view AS
SELECT 
    u.uid,
    u.uname,
    COUNT(DISTINCT o.oid) AS total_orders,
    COALESCE(SUM(od.unit_price * od.qty), 0) AS total_spent,  -- 新版：使用unit_price
    MAX(o.odate) AS last_order_date,
    MAX(o.created_at) AS last_order_time
FROM users u
LEFT JOIN orders o ON u.uid = o.uid AND o.status != 'cancelled'
LEFT JOIN orders_dishes od ON o.oid = od.oid
GROUP BY u.uid, u.uname;

-- 使用示例：
-- SELECT * FROM user_order_stats_view WHERE uid = '某个用户ID';

