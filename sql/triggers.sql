-- 触发器示例
-- 作用：在数据库层面自动执行某些操作
-- 原理：当特定事件（INSERT/UPDATE/DELETE）发生时，自动执行触发器中的SQL

-- 示例1：订单创建时自动更新备料表
-- TODO: 实现触发器逻辑
-- 当orders_dishes表插入新记录时，自动计算并更新preparations表

CREATE OR REPLACE FUNCTION update_preparation_on_order()
RETURNS TRIGGER AS $$
BEGIN
    -- TODO: 根据订单项中的菜品，查询菜品包含的食材
    -- 根据食材和数量，计算所需食材重量
    -- 更新或插入preparations表
    
    -- 伪代码：
    -- 1. 查询订单日期：SELECT odate FROM orders WHERE oid = NEW.oid
    -- 2. 查询菜品食材：SELECT iid, weight FROM dishes_ingredients WHERE did = NEW.did
    -- 3. 计算所需重量：weight * NEW.qty
    -- 4. INSERT INTO preparations (pdate, iid, required_g) VALUES (...)
    --    或 UPDATE preparations SET required_g = required_g + ... WHERE ...
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建触发器
-- TODO: 在orders_dishes表上创建触发器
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

