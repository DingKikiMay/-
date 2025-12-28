"""
NRV（营养素参考值）数据访问层
TODO: 实现NRV相关的数据库操作
"""
from typing import Optional, Dict, Any
from backend.database import get_db_cursor


class NRVDAO:
    """NRV数据访问对象"""
    
    @staticmethod
    def get_nrv_by_nutrient(nutrient: str) -> Optional[float]:
        """
        根据营养素名称查询NRV值
        参数：nutrient - 营养素名称（如"energy", "protein"）
        返回：NRV值，如果不存在返回None
        """
        with get_db_cursor() as cursor:
            # TODO: 查询NRV值
            # SQL: SELECT nrv_value FROM nrv WHERE nutrient = %s
            cursor.execute(
                "SELECT nrv_value FROM nrv WHERE nutrient = %s",
                (nutrient,)
            )
            result = cursor.fetchone()
            
            if result and result[0]:
                return float(result[0])
            return None
    
    @staticmethod
    def get_all_nrv() -> Dict[str, float]:
        """
        获取所有NRV值
        返回格式：{"energy": 8400.0, "protein": 60.0, ...}
        """
        with get_db_cursor() as cursor:
            # TODO: 查询所有NRV值
            cursor.execute("SELECT nutrient, nrv_value FROM nrv")
            results = cursor.fetchall()
            
            return {
                row[0]: float(row[1]) if row[1] else 0.0
                for row in results
            }

