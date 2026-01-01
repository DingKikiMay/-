"""
菜品数据访问层
TODO: 实现菜品相关的数据库操作
"""
from typing import Optional, Any,Dict, List
from uuid import UUID
from backend.database import get_db_cursor


class DishDAO:
    """菜品数据访问对象"""
    
    @staticmethod
    def get_dish_by_id(did: UUID) -> Optional[Dict[str, Any]]:
        """
        根据菜品ID查询菜品
        """
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT did, dname, price, COALESCE(available, true) FROM dishes WHERE did = %s",
                (did,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "did": result[0],
                    "dname": result[1],
                    "price": float(result[2]) if result[2] else 0.0,  # 转换为 float，避免 Decimal 类型问题
                    "available": result[3] if len(result) > 3 else True  # 支持 available 字段
                }
            return None
    
    @staticmethod
    def get_all_dishes(available_only: bool = False) -> List[Dict[str, Any]]:
        """
        获取所有菜品
        参数：available_only - 如果为True，只返回已上架的菜品
        """
        with get_db_cursor() as cursor:
            if available_only:
                cursor.execute("SELECT did, dname, price, COALESCE(available, true) FROM dishes WHERE COALESCE(available, true) = true ORDER BY dname")
            else:
                cursor.execute("SELECT did, dname, price, COALESCE(available, true) FROM dishes ORDER BY dname")
            results = cursor.fetchall()
            
            return [
                {
                    "did": row[0],
                    "dname": row[1],
                    "price": float(row[2]) if row[2] else 0.0,
                    "available": row[3] if len(row) > 3 else True
                }
                for row in results
            ]
    
    @staticmethod
    def create_dish(conn, dname: str, price: float, ingredients: list | None = None, available: bool = True, did: UUID = None) -> Dict[str, Any]:
        """
        创建菜品
        参数：conn - 数据库连接（事务），dname - 菜品名称，price - 价格，available - 是否上架，did - 菜品ID（可选，如果不提供则自动生成）
        返回：创建的菜品信息
        """
        from uuid import uuid4
        
        # 如果没有提供 did，则自动生成
        if did is None:
            did = uuid4()
        
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO dishes (did, dname, price, available) VALUES (%s, %s, %s, %s)",
                (did, dname, price, available)
            )
            # 如果提供了食材列表，则同时插入 dishes_ingredients
            if ingredients:
                for portion in ingredients:
                    cursor.execute(
                    "INSERT INTO dishes_ingredients (did, iid, weight) VALUES (%s, %s, %s)",
                    (did, portion["iid"], portion["weight"])
                )
            # 返回创建的菜品信息
            return {
                "did": did,
                "dname": dname,
                "price": float(price),
                "available": available
            }
    
    @staticmethod
    def update_dish_availability(conn, did: UUID, available: bool) -> bool:
        """
        更新菜品上架/下架状态
        参数：conn - 数据库连接，did - 菜品ID，available - 是否上架
        返回：是否更新成功
        """
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE dishes SET available = %s WHERE did = %s",
                (available, did)
            )
            return cursor.rowcount > 0
    
    @staticmethod
    def get_dish_ingredients(did: UUID) -> List[Dict[str, Any]]:
        """
        获取菜品包含的食材及重量
        返回：食材列表，每个元素包含iid和weight
        """
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT iid, weight FROM dishes_ingredients WHERE did = %s",
                (did,)
            )
            results = cursor.fetchall()
            
            return [
                {
                    "iid": row[0],
                    "weight": float(row[1]) if row[1] else 0.0
                }
                for row in results
            ]

