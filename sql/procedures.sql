-- 存储过程示例
-- 作用：预编译的SQL函数，可以在应用层调用，提高性能
-- 原理：将复杂逻辑封装在数据库中，减少网络传输

-- 示例1：计算菜品的总营养成分
-- 注意：cafeteria-v2.sql中已有recalculate_dish_nrv()函数用于计算NRV百分比
-- 此函数用于返回营养成分的绝对值（与recalculate_dish_nrv功能不同，不冲突）
-- 输入：菜品ID (did)
-- 输出：能量、蛋白质、脂肪、碳水化合物、钠的总量（绝对值）

CREATE OR REPLACE FUNCTION calculate_dish_nutrition(p_did UUID)
RETURNS TABLE (
    total_energy NUMERIC,
    total_protein NUMERIC,
    total_fat NUMERIC,
    total_carbohydrates NUMERIC,
    total_sodium NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COALESCE(SUM(i.energy * di.weight / 100), 0) AS total_energy,
        COALESCE(SUM(i.protein * di.weight / 100), 0) AS total_protein,
        COALESCE(SUM(i.fat * di.weight / 100), 0) AS total_fat,
        COALESCE(SUM(i.carbohydrates * di.weight / 100), 0) AS total_carbohydrates,
        COALESCE(SUM(i.sodium * di.weight / 100), 0) AS total_sodium
    FROM dishes_ingredients di
    JOIN ingredients i ON di.iid = i.iid
    WHERE di.did = p_did;
END;
$$ LANGUAGE plpgsql;

-- 调用示例（在Python中）：
-- cursor.execute("SELECT * FROM calculate_dish_nutrition(%s)", (did,))

-- 示例2：计算订单的总营养成分
-- 输入：订单ID (oid)
-- 输出：订单中所有菜品的总营养成分（考虑数量）
-- 已适配新版数据库结构

CREATE OR REPLACE FUNCTION calculate_order_nutrition(p_oid UUID)
RETURNS TABLE (
    total_energy NUMERIC,
    total_protein NUMERIC,
    total_fat NUMERIC,
    total_carbohydrates NUMERIC,
    total_sodium NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COALESCE(SUM(nut.total_energy * od.qty), 0) AS total_energy,
        COALESCE(SUM(nut.total_protein * od.qty), 0) AS total_protein,
        COALESCE(SUM(nut.total_fat * od.qty), 0) AS total_fat,
        COALESCE(SUM(nut.total_carbohydrates * od.qty), 0) AS total_carbohydrates,
        COALESCE(SUM(nut.total_sodium * od.qty), 0) AS total_sodium
    FROM orders_dishes od
    CROSS JOIN LATERAL calculate_dish_nutrition(od.did) AS nut
    WHERE od.oid = p_oid;
END;
$$ LANGUAGE plpgsql;

-- 示例3：生成未来N天的备料清单
-- 输入：起始日期、天数
-- 输出：每个食材的总需求量
-- 已适配新版数据库结构（使用meal_slot，排除已取消订单）

CREATE OR REPLACE FUNCTION generate_preparation_list(
    p_start_date DATE,
    p_days INT
)
RETURNS TABLE (
    iid UUID,
    iname VARCHAR(50),
    total_required_g NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        i.iid,
        i.iname,
        COALESCE(SUM(di.weight * od.qty), 0) AS total_required_g
    FROM orders o
    JOIN orders_dishes od ON o.oid = od.oid
    JOIN dishes_ingredients di ON od.did = di.did
    JOIN ingredients i ON di.iid = i.iid
    WHERE o.odate >= p_start_date 
      AND o.odate < p_start_date + INTERVAL '1 day' * p_days
      AND o.status != 'cancelled'
    GROUP BY i.iid, i.iname
    ORDER BY total_required_g DESC;
END;
$$ LANGUAGE plpgsql;

