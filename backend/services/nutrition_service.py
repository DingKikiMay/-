"""
营养分析服务
作用：实现营养分析相关的业务逻辑
原理：根据订单查询菜品和食材，计算营养成分，对比NRV值
"""
from typing import Dict, Any
from uuid import UUID
from backend.dao.order_dao import OrderDAO
from backend.dao.dish_dao import DishDAO
from backend.dao.ingredient_dao import IngredientDAO
from backend.dao.nrv_dao import NRVDAO

class NutritionService:
    """营养分析服务类"""
    
    @staticmethod
    def analyze_order_nutrition(oid: UUID) -> Dict[str, Any]:
        """
        分析订单的营养成分
        
        步骤：
        1. 获取订单的所有订单项
        2. 对每个订单项：
           - 查询菜品包含的食材及重量（通过dishes_ingredients表）
           - 查询食材的营养成分（每100g）
           - 计算实际营养成分 = 营养成分 * (重量/100) * 数量
        3. 累加所有营养成分
        4. 查询NRV表
        5. 计算NRV占比 = (实际值 / NRV值) * 100
        
        返回格式：
        {
            "oid": "...",
            "total_nutrition": {
                "energy": 1500.0,      # 总能量（kcal）
                "protein": 50.0,       # 总蛋白质（g）
                "fat": 30.0,           # 总脂肪（g）
                "carbohydrates": 200.0, # 总碳水化合物（g）
                "sodium": 2000.0       # 总钠（mg）
            },
            "nrv_percentages": {
                "energy": 75.0,        # 75% of NRV
                "protein": 83.3,
                "fat": 50.0,
                "carbohydrates": 66.7,
                "sodium": 100.0
            }
        }
        """
        # 步骤1 - 获取订单项
        order_items = OrderDAO.get_order_items(oid)
        
        # 初始化营养成分累加器
        total_nutrition = {
            "energy": 0.0,
            "protein": 0.0,
            "fat": 0.0,
            "carbohydrates": 0.0,
            "sodium": 0.0
        }
        
        # 步骤2 - 遍历每个订单项，计算营养成分
        for item in order_items:
            did = item["did"]
            qty = item["qty"]
            
            # 获取菜品包含的食材
            dish_ingredients = DishDAO.get_dish_ingredients(did)
            
            for di in dish_ingredients:
                iid = di["iid"]
                weight = float(di["weight"])  # 食材重量（g）
                
                # 获取食材的营养成分（每100g）
                nutrition_per_100g = IngredientDAO.get_ingredient_nutrition_per_100g(iid)
                if not nutrition_per_100g:
                    continue
                
                # 计算实际营养成分 = 营养成分 * (重量/100) * 数量
                # 例如：能量100kcal/100g，使用50g，数量2份
                # 实际能量 = 100 * (50/100) * 2 = 100 kcal
                actual_energy = nutrition_per_100g["energy"] * (weight / 100.0) * qty
                actual_protein = nutrition_per_100g["protein"] * (weight / 100.0) * qty
                actual_fat = nutrition_per_100g["fat"] * (weight / 100.0) * qty
                actual_carbohydrates = nutrition_per_100g["carbohydrates"] * (weight / 100.0) * qty
                actual_sodium = nutrition_per_100g["sodium"] * (weight / 100.0) * qty
                
                # 累加
                total_nutrition["energy"] += actual_energy
                total_nutrition["protein"] += actual_protein
                total_nutrition["fat"] += actual_fat
                total_nutrition["carbohydrates"] += actual_carbohydrates
                total_nutrition["sodium"] += actual_sodium
        
        # 步骤3 - 查询NRV值
        nrv_values = NRVDAO.get_all_nrv()
        
        # 步骤4 - 计算NRV占比
        nrv_percentages = {}
        nutrient_mapping = {
            "energy": "energy",
            "protein": "protein",
            "fat": "fat",
            "carbohydrates": "carbohydrates",
            "sodium": "sodium"
        }
        
        for key, nrv_key in nutrient_mapping.items():
            nrv_value = nrv_values.get(nrv_key, 0)
            if nrv_value > 0:
                percentage = (total_nutrition[key] / nrv_value) * 100
                nrv_percentages[key] = round(percentage, 2)
            else:
                nrv_percentages[key] = 0.0
        
        return {
            "oid": str(oid),
            "total_nutrition": total_nutrition,
            "nrv_percentages": nrv_percentages
        }

