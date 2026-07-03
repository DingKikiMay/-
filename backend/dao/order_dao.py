"""
订单数据访问层
作用：封装所有与订单表相关的数据库操作
原理：使用psycopg2执行SQL，其他层通过DAO访问数据库
"""
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from datetime import date
from backend.database import get_db_cursor


class OrderDAO:
    """订单数据访问对象"""
    
    # 创建订单和订单项需要使用事务管理，应该在service层实现，而不是dao层
    # get_db_cursor()实现的是一次DAO调用 = 一个事务，不能用于创建订单和订单项
    @staticmethod
    def create_order(conn, uid: UUID, odate: date, meal_slot: str, status: str = "pending") -> UUID:
        """
        创建订单
        参数：用户ID、日期、餐次（'lunch'/'dinner'）、状态
        返回：订单ID
        """
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO orders (uid, odate, meal_slot, status)
                VALUES (%s, %s, %s, %s)
                RETURNING oid
                """,
                (uid, odate, meal_slot, status)
            )
            
            return cur.fetchone()[0]
    
    @staticmethod
    def create_order_item(conn, oid: UUID, did: UUID, qty: int, unit_price: float, note: Optional[str] = None):
        """
        创建订单项
        参数：订单ID、菜品ID、数量、单价、备注
        """
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO orders_dishes (oid, did, qty, unit_price, note)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (oid, did, qty, unit_price, note)
            )
    
    @staticmethod
    def get_order_by_id(oid: UUID, conn=None) -> Optional[Dict[str, Any]]:
        """
        根据订单ID查询订单
        参数：oid - 订单ID，conn - 可选的数据库连接（如果提供则使用该连接，否则创建新连接）
        返回：订单字典，如果不存在返回None
        """
        if conn:
            # 使用提供的连接（事务内）
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT oid, uid, odate, meal_slot, status, pickup_qr, created_at FROM orders WHERE oid = %s",
                    (oid,)
                )
                result = cursor.fetchone()
                
                if result:
                    return {
                        "oid": result[0],
                        "uid": result[1],
                        "odate": result[2],
                        "meal_slot": result[3],
                        "status": result[4],
                        "pickup_qr": result[5],
                        "created_at": result[6]
                    }
                return None
        else:
            # 创建新连接
            with get_db_cursor() as cursor:
                cursor.execute(
                    "SELECT oid, uid, odate, meal_slot, status, pickup_qr, created_at FROM orders WHERE oid = %s",
                    (oid,)
                )
                result = cursor.fetchone()
                
                if result:
                    return {
                        "oid": result[0],
                        "uid": result[1],
                        "odate": result[2],
                        "meal_slot": result[3],
                        "status": result[4],
                        "pickup_qr": result[5],
                        "created_at": result[6]
                    }
                return None
    
    @staticmethod
    def get_order_items(oid: UUID, conn=None) -> List[Dict[str, Any]]:
        """
        获取订单的所有订单项
        参数：oid - 订单ID，conn - 可选的数据库连接（如果提供则使用该连接，否则创建新连接）
        返回：订单项列表
        """
        if conn:
            # 使用提供的连接（事务内）
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT oid, did, qty, unit_price, note FROM orders_dishes WHERE oid = %s",
                    (oid,)
                )
                results = cursor.fetchall()
                
                return [
                    {
                        "oid": row[0],
                        "did": row[1],
                        "qty": row[2],
                        "unit_price": float(row[3]) if row[3] else 0.0,
                        "note": row[4]
                    }
                    for row in results
                ]
        else:
            # 创建新连接
            with get_db_cursor() as cursor:
                cursor.execute(
                    "SELECT oid, did, qty, unit_price, note FROM orders_dishes WHERE oid = %s",
                    (oid,)
                )
                results = cursor.fetchall()
                
                return [
                    {
                        "oid": row[0],
                        "did": row[1],
                        "qty": row[2],
                        "unit_price": float(row[3]) if row[3] else 0.0,
                        "note": row[4]
                    }
                    for row in results
                ]
    
    @staticmethod
    def update_order_status(conn, oid: UUID, status: str) -> bool:
        """
        更新订单状态
        参数：订单ID、新状态
        返回：是否更新成功
        """
        with conn.cursor() as cursor:
            cursor.execute(
                """
                UPDATE orders 
                SET status = %s
                WHERE oid = %s
                """,
                (status, oid)
            )
            return cursor.rowcount > 0
    
    @staticmethod
    def update_pickup_qr(conn, oid: UUID, qr_code: UUID):
        """
        更新订单的取餐二维码
        """
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE orders SET pickup_qr = %s WHERE oid = %s",
                (qr_code, oid)
            )
    
    @staticmethod
    def get_orders_by_user(uid: UUID) -> List[Dict[str, Any]]:
        """
        获取用户的所有订单
        """
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT oid, uid, odate, meal_slot, status, pickup_qr, created_at FROM orders WHERE uid = %s ORDER BY odate DESC, created_at DESC",
                (uid,)
            )
            results = cursor.fetchall()
            
            return [
                {
                    "oid": row[0],
                    "uid": row[1],
                    "odate": row[2],
                    "meal_slot": row[3],
                    "status": row[4],
                    "pickup_qr": row[5],
                    "created_at": row[6]
                }
                for row in results
            ]
    
    @staticmethod
    def get_orders_by_date_range(start_date: date, end_date: date, status_filter: str = None) -> List[Dict[str, Any]]:
        """
        根据日期范围查询订单
        参数：start_date - 开始日期，end_date - 结束日期，status_filter - 状态过滤（如'confirmed'）
        返回：订单列表
        """
        with get_db_cursor() as cursor:
            if status_filter:
                # 如果指定了状态过滤，只查询该状态的订单
                cursor.execute(
                    "SELECT oid, uid, odate, meal_slot, status, pickup_qr, created_at FROM orders WHERE odate >= %s AND odate <= %s AND status = %s ORDER BY odate ASC, created_at ASC",
                    (start_date, end_date, status_filter)
                )
            else:
                # 默认排除已取消的订单
                cursor.execute(
                    "SELECT oid, uid, odate, meal_slot, status, pickup_qr, created_at FROM orders WHERE odate >= %s AND odate <= %s AND status != 'cancelled' ORDER BY odate ASC, created_at ASC",
                    (start_date, end_date)
                )
            results = cursor.fetchall()
            
            return [
                {
                    "oid": row[0],
                    "uid": row[1],
                    "odate": row[2],
                    "meal_slot": row[3],
                    "status": row[4],
                    "pickup_qr": row[5],
                    "created_at": row[6]
                }
                for row in results
            ]
    
    @staticmethod
    def get_orders_by_user_and_date(uid: UUID, target_date: date) -> List[Dict[str, Any]]:
        """
        获取用户某一天的所有订单
        参数：uid - 用户ID，target_date - 目标日期
        返回：订单列表
        """
        with get_db_cursor() as cursor:
            cursor.execute(
                """
                SELECT oid, uid, odate, meal_slot, status, pickup_qr, created_at 
                FROM orders 
                WHERE uid = %s AND odate = %s AND status != 'cancelled'
                ORDER BY meal_slot ASC, created_at ASC
                """,
                (uid, target_date)
            )
            results = cursor.fetchall()
            
            return [
                {
                    "oid": row[0],
                    "uid": row[1],
                    "odate": row[2],
                    "meal_slot": row[3],
                    "status": row[4],
                    "pickup_qr": row[5],
                    "created_at": row[6]
                }
                for row in results
            ]

