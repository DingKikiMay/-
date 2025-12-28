"""
食材数据访问层
TODO: 实现食材相关的数据库操作
"""
from typing import Optional, Dict, Any, List
from uuid import UUID
from backend.database import get_db_cursor


class IngredientDAO:
    """食材数据访问对象"""
    
    @staticmethod
    def get_ingredient_by_id(iid: UUID) -> Optional[Dict[str, Any]]:
        """
        根据食材ID查询食材
        TODO: 实现查询逻辑
        SQL: SELECT * FROM ingredients WHERE iid = %s
        """
        with get_db_cursor() as cursor:
            # TODO: 实现查询
            cursor.execute(
                """
                SELECT iid, iname, energy, protein, fat, carbohydrates, sodium 
                FROM ingredients 
                WHERE iid = %s
                """,
                (iid,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "iid": result[0],
                    "iname": result[1],
                    "energy": result[2],
                    "protein": result[3],
                    "fat": result[4],
                    "carbohydrates": result[5],
                    "sodium": result[6]
                }
            return None
    
    @staticmethod
    def get_all_ingredients() -> List[Dict[str, Any]]:
        """
        获取所有食材
        """
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT iid, iname, energy, protein, fat, carbohydrates, sodium FROM ingredients ORDER BY iname"
            )
            results = cursor.fetchall()
            
            return [
                {
                    "iid": row[0],
                    "iname": row[1],
                    "energy": row[2],
                    "protein": row[3],
                    "fat": row[4],
                    "carbohydrates": row[5],
                    "sodium": row[6]
                }
                for row in results
            ]
    
    @staticmethod
    def get_ingredient_nutrition_per_100g(iid: UUID) -> Optional[Dict[str, float]]:
        """
        获取食材每100g的营养成分
        返回格式：{"energy": 100.0, "protein": 10.0, ...}
        """
        ingredient = IngredientDAO.get_ingredient_by_id(iid)
        if not ingredient:
            return None
        
        return {
            "energy": float(ingredient["energy"]) if ingredient["energy"] else 0.0,
            "protein": float(ingredient["protein"]) if ingredient["protein"] else 0.0,
            "fat": float(ingredient["fat"]) if ingredient["fat"] else 0.0,
            "carbohydrates": float(ingredient["carbohydrates"]) if ingredient["carbohydrates"] else 0.0,
            "sodium": float(ingredient["sodium"]) if ingredient["sodium"] else 0.0
        }

