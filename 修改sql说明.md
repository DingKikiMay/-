# 修改sql说明

- 本系统中订单主键 oid 采用数据库端 UUID 自动生成（`DEFAULT gen_random_uuid()`），并通过 `RETURNING` 在同一事务中返回，以保证主键生成与订单创建的原子性与一致性。
