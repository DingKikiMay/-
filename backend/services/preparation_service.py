"""
备料预测服务
作用：根据未来订单预测需要的食材数量
原理：查询未来N天的订单，统计每个食材的需求量
"""
from datetime import date, timedelta
from typing import List, Dict, Any
from backend.dao.order_dao import OrderDAO
from backend.dao.dish_dao import DishDAO
from backend.dao.ingredient_dao import IngredientDAO


class PreparationService:
    """备料预测服务类"""
    
    @staticmethod
    def predict_preparation(days: int = 7) -> List[Dict[str, Any]]:
        """
        预测未来N天需要的食材
        
        步骤：
        1. 计算日期范围（今天到未来N天）
        2. 查询未来N天的所有订单（status != 'cancelled'）
        3. 对每个订单：
           - 获取订单项
           - 查询每个菜品需要的食材及重量
           - 累加食材需求（按食材分组）
        4. 返回备料清单
        
        参数：
        days - 预测天数（默认7天）
        
        返回格式：
        [
            {
                "iid": "...",
                "iname": "鸡蛋",
                "required_g": 5000.0  # 需要的总重量（g）
            },
            ...
        ]
        """
        # 步骤1 - 计算日期范围
        today = date.today()
        end_date = today + timedelta(days=days)
        
        # 步骤2 - 查询未来N天的订单（只查询已确认的订单，用于备料预测）
        orders = OrderDAO.get_orders_by_date_range(today, end_date, status_filter='confirmed')
        
        # 食材需求字典：{iid: {"iname": "...", "required_g": 0.0}}
        ingredient_requirements = {}
        
        # 步骤3 - 遍历订单，统计食材需求
        for order in orders:
            items = OrderDAO.get_order_items(order["oid"])
            for item in items:
                did = item["did"]
                qty = item["qty"]
                
                # 获取菜品包含的食材
                dish_ingredients = DishDAO.get_dish_ingredients(did)
                for di in dish_ingredients:
                    iid = di["iid"]
                    weight = float(di["weight"])  # 食材重量（g）
                    
                    # 获取食材名称（如果还没有）
                    if iid not in ingredient_requirements:
                        ingredient = IngredientDAO.get_ingredient_by_id(iid)
                        if ingredient:
                            ingredient_requirements[iid] = {
                                "iname": ingredient["iname"],
                                "required_g": 0.0
                            }
                        else:
                            # 如果食材不存在，跳过
                            continue
                    
                    # 累加需求：食材重量 * 订单项数量
                    ingredient_requirements[iid]["required_g"] += weight * qty
        
        # 步骤4 - 转换为列表格式
        result = [
            {
                "iid": iid,
                "iname": info["iname"],
                "required_g": round(info["required_g"], 2)
            }
            for iid, info in ingredient_requirements.items()
        ]
        
        # 按需求重量降序排序
        result.sort(key=lambda x: x["required_g"], reverse=True)
        
        return result

