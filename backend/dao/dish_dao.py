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
                "SELECT did, dname, price FROM dishes WHERE did = %s",
                (did,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "did": result[0],
                    "dname": result[1],
                    "price": result[2]
                }
            return None
    
    @staticmethod
    def get_all_dishes() -> List[Dict[str, Any]]:
        """
        获取所有菜品
        """
        with get_db_cursor() as cursor:
            cursor.execute("SELECT did, dname, price FROM dishes ORDER BY dname")
            results = cursor.fetchall()
            
            return [
                {
                    "did": row[0],
                    "dname": row[1],
                    "price": float(row[2]) if row[2] else 0.0
                }
                for row in results
            ]
    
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
    
    @staticmethod
    def create_dish(conn, did: UUID, dname: str, price: float) -> Dict[str, Any]:
        """
        创建菜品
        参数：conn - 数据库连接（事务），did - 菜品ID，dname - 菜品名称，price - 价格
        返回：创建的菜品信息
        """
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO dishes (did, dname, price) VALUES (%s, %s, %s)",
                (did, dname, price)
            )
        
        # 返回创建的菜品信息
        return {
            "did": did,
            "dname": dname,
            "price": price
        }

