-- 存储过程示例
-- 作用：预编译的SQL函数，可以在应用层调用，提高性能
-- 原理：将复杂逻辑封装在数据库中，减少网络传输

-- 示例1：计算菜品的总营养成分
-- TODO: 实现存储过程
-- 输入：菜品ID (did)
-- 输出：能量、蛋白质、脂肪、碳水化合物、钠的总量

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
        SUM(i.energy * di.weight / 100) AS total_energy,
        SUM(i.protein * di.weight / 100) AS total_protein,
        SUM(i.fat * di.weight / 100) AS total_fat,
        SUM(i.carbohydrates * di.weight / 100) AS total_carbohydrates,
        SUM(i.sodium * di.weight / 100) AS total_sodium
    FROM dishes_ingredients di
    JOIN ingredients i ON di.iid = i.iid
    WHERE di.did = p_did;
END;
$$ LANGUAGE plpgsql;

-- 调用示例（在Python中）：
-- cursor.execute("SELECT * FROM calculate_dish_nutrition(%s)", (did,))

-- 示例2：计算订单的总营养成分
-- TODO: 实现存储过程
-- 输入：订单ID (oid)
-- 输出：订单中所有菜品的总营养成分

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
        SUM(nut.energy * od.qty) AS total_energy,
        SUM(nut.protein * od.qty) AS total_protein,
        SUM(nut.fat * od.qty) AS total_fat,
        SUM(nut.carbohydrates * od.qty) AS total_carbohydrates,
        SUM(nut.sodium * od.qty) AS total_sodium
    FROM orders_dishes od
    CROSS JOIN LATERAL calculate_dish_nutrition(od.did) AS nut
    WHERE od.oid = p_oid;
END;
$$ LANGUAGE plpgsql;

-- 示例3：生成未来N天的备料清单
-- TODO: 实现存储过程
-- 输入：起始日期、天数
-- 输出：每个食材的总需求量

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
        SUM(di.weight * od.qty) AS total_required_g
    FROM orders o
    JOIN orders_dishes od ON o.oid = od.oid
    JOIN dishes_ingredients di ON od.did = di.did
    JOIN ingredients i ON di.iid = i.iid
    WHERE o.odate >= p_start_date 
      AND o.odate < p_start_date + INTERVAL '1 day' * p_days
      AND o.status != 'cancelled'
    GROUP BY i.iid, i.iname;
END;
$$ LANGUAGE plpgsql;

