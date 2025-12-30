# SQL文件冲突检查报告

## 📋 检查日期

2024年

## 🔍 检查范围

- **基本数据库文件**：`cafeteria-v2.sql`、`insert.sql`
- **其他SQL文件**：`triggers.sql`、`procedures.sql`、`views.sql`、`indexes.sql`

## ✅ 检查结果

### 1. triggers.sql

**状态**：✅ 无冲突（已修复）

**说明**：
- `update_preparation_on_order()` 函数是新的触发器函数，与 `cafeteria-v2.sql` 中的 `trigger_recalc_nrv()` 不冲突
- 已实现完整的触发器逻辑，适配新版数据库结构
- 触发器创建语句已注释，可根据需要启用

### 2. procedures.sql

**状态**：✅ 无冲突（已修复）

**说明**：
- `calculate_dish_nutrition()` 函数与 `cafeteria-v2.sql` 中的 `recalculate_dish_nrv()` 功能不同：
  - `recalculate_dish_nrv()`：计算NRV百分比并存储到 `dish_nrv` 表
  - `calculate_dish_nutrition()`：返回营养成分的绝对值（不存储）
- 所有函数已适配新版数据库结构
- 添加了 `COALESCE` 处理NULL值

### 3. views.sql

**状态**：⚠️ 发现冲突（已修复）

**冲突内容**：

#### 冲突1：order_detail_view 视图

**问题**：
- ❌ 使用了 `o.otime` 字段（已移除）
- ❌ 使用了 `od.o_dno` 字段（已移除）
- ❌ 使用 `d.price * od.qty` 计算总价（应使用 `od.unit_price`）

**修复**：
- ✅ 使用 `o.meal_slot` 替代 `o.otime`
- ✅ 添加 `o.created_at` 字段
- ✅ 移除 `od.o_dno`，使用 `od.oid` 作为标识
- ✅ 使用 `od.unit_price * od.qty` 计算总价
- ✅ 保留 `d.price` 作为当前价格（可能已变化）

#### 冲突2：user_order_stats_view 视图

**问题**：
- ❌ 使用 `d.price * od.qty` 计算总消费（应使用 `od.unit_price`）

**修复**：
- ✅ 使用 `od.unit_price * od.qty` 计算总消费
- ✅ 添加 `COALESCE` 处理NULL值
- ✅ 排除已取消订单（`o.status != 'cancelled'`）
- ✅ 添加 `last_order_time` 字段

### 4. indexes.sql

**状态**：✅ 无冲突

**说明**：
- 所有索引定义与新版数据库结构兼容
- 索引字段在新版表中都存在

## 📝 修复内容总结

### views.sql 修复

1. **order_detail_view**：
   ```sql
   -- 旧版（冲突）
   o.otime,
   od.o_dno,
   (d.price * od.qty) AS item_total
   
   -- 新版（已修复）
   o.meal_slot,
   o.created_at,
   od.unit_price,
   (od.unit_price * od.qty) AS item_total
   ```

2. **user_order_stats_view**：
   ```sql
   -- 旧版（冲突）
   SUM(d.price * od.qty) AS total_spent
   
   -- 新版（已修复）
   COALESCE(SUM(od.unit_price * od.qty), 0) AS total_spent
   ```

### procedures.sql 修复

1. 添加 `COALESCE` 处理NULL值
2. 添加注释说明与 `recalculate_dish_nrv()` 的区别
3. 优化查询逻辑

### triggers.sql 修复

1. 实现完整的触发器逻辑
2. 适配新版数据库结构
3. 处理已取消订单的情况

## ✅ 验证清单

执行以下SQL验证修复后的文件：

```sql
-- 1. 验证视图
SELECT * FROM order_detail_view LIMIT 5;
SELECT * FROM user_order_stats_view LIMIT 5;
SELECT * FROM dish_nutrition_view LIMIT 5;

-- 2. 验证存储过程
SELECT * FROM calculate_dish_nutrition('某个菜品ID');
SELECT * FROM calculate_order_nutrition('某个订单ID');
SELECT * FROM generate_preparation_list(CURRENT_DATE, 7);

-- 3. 验证触发器（如果启用）
-- 创建测试订单，检查preparations表是否自动更新
```

## 📚 执行顺序建议

1. **cafeteria-v2.sql** - 创建表结构和基础函数/触发器
2. **insert.sql** - 插入测试数据（包含nrv_standard表）
3. **indexes.sql** - 创建索引（可选，提高查询性能）
4. **views.sql** - 创建视图（可选，简化查询）
5. **procedures.sql** - 创建存储过程（可选，封装复杂逻辑）
6. **triggers.sql** - 创建额外触发器（可选，自动更新备料表）

## ⚠️ 注意事项

1. **视图依赖**：视图依赖于表结构，如果表结构变化，需要重新创建视图
2. **函数命名**：`calculate_dish_nutrition()` 和 `recalculate_dish_nrv()` 功能不同，不冲突
3. **触发器**：`triggers.sql` 中的触发器是可选的，如果不需要自动更新备料表，可以不启用
4. **索引**：索引可以提高查询性能，但会增加INSERT/UPDATE的开销

## 🎯 结论

所有SQL文件已检查并修复冲突，现在可以安全地按顺序执行：

1. ✅ `cafeteria-v2.sql` - 基础结构
2. ✅ `insert.sql` - 测试数据
3. ✅ `indexes.sql` - 索引优化
4. ✅ `views.sql` - 视图（已修复冲突）
5. ✅ `procedures.sql` - 存储过程（已优化）
6. ✅ `triggers.sql` - 触发器（已实现）

---

**修复完成！** ✅

