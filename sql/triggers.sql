-- 触发器示例
-- 作用：在数据库层面自动执行某些操作
-- 原理：当特定事件（INSERT/UPDATE/DELETE）发生时，自动执行触发器中的SQL

-- 示例1：订单创建时自动更新备料表
-- 当orders_dishes表插入新记录时，自动计算并更新preparations表
-- 已适配新版数据库结构（使用meal_slot，排除已取消订单）

CREATE OR REPLACE FUNCTION update_preparation_on_order()
RETURNS TRIGGER AS $$
DECLARE
    v_odate DATE;
    v_status VARCHAR(10);
    v_iid UUID;
    v_weight NUMERIC;
    v_required_g NUMERIC;
BEGIN
    -- 1. 查询订单日期和状态
    SELECT o.odate, o.status INTO v_odate, v_status
    FROM orders o
    WHERE o.oid = NEW.oid;
    
    -- 只处理非取消状态的订单
    IF v_status = 'cancelled' THEN
        RETURN NEW;
    END IF;
    
    -- 2. 遍历菜品包含的食材
    FOR v_iid, v_weight IN
        SELECT di.iid, di.weight
        FROM dishes_ingredients di
        WHERE di.did = NEW.did
    LOOP
        -- 3. 计算所需重量：食材重量 * 订单项数量
        v_required_g := v_weight * NEW.qty;
        
        -- 4. 更新或插入preparations表
        INSERT INTO preparations (pdate, iid, required_g)
        VALUES (v_odate, v_iid, v_required_g)
        ON CONFLICT (pdate, iid)
        DO UPDATE SET
            required_g = preparations.required_g + v_required_g;
    END LOOP;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建触发器（可选，如果需要自动更新备料表）
-- 注意：如果不需要自动更新，可以注释掉
-- CREATE TRIGGER trigger_update_preparation
--     AFTER INSERT ON orders_dishes
--     FOR EACH ROW
--     EXECUTE FUNCTION update_preparation_on_order();

-- 示例2：订单状态变更时记录日志（可选）
-- CREATE TABLE order_status_log (
--     log_id SERIAL PRIMARY KEY,
--     oid UUID NOT NULL,
--     old_status VARCHAR(10),
--     new_status VARCHAR(10),
--     change_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );
--
-- CREATE OR REPLACE FUNCTION log_order_status_change()
-- RETURNS TRIGGER AS $$
-- BEGIN
--     IF OLD.status != NEW.status THEN
--         INSERT INTO order_status_log (oid, old_status, new_status)
--         VALUES (NEW.oid, OLD.status, NEW.status);
--     END IF;
--     RETURN NEW;
-- END;
-- $$ LANGUAGE plpgsql;
--
-- CREATE TRIGGER trigger_log_status_change
--     AFTER UPDATE ON orders
--     FOR EACH ROW
--     EXECUTE FUNCTION log_order_status_change();

