"""
营养分析API路由
作用：提供营养分析相关的API接口
"""
from fastapi import APIRouter, HTTPException
from uuid import UUID
from backend.services.nutrition_service import NutritionService

router = APIRouter()


@router.get("/order/{oid}")
async def get_order_nutrition(oid: UUID):
    """
    获取订单的营养分析报告
    GET /api/nutrition/order/{oid}
    
    返回：订单的营养成分和NRV占比
    """
    try:
        result = NutritionService.analyze_order_nutrition(oid)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"营养分析失败: {str(e)}")


# 备料预测路由
@router.get("/preparation")
async def get_preparation_prediction(days: int = 7):
    """
    获取未来N天的备料预测
    GET /api/nutrition/preparation?days=7
    
    参数：
    days - 预测天数（默认7天）
    
    返回：备料清单
    """
    try:
        from backend.services.preparation_service import PreparationService
        result = PreparationService.predict_preparation(days)
        return {"days": days, "ingredients": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"备料预测失败: {str(e)}")


# TODO: 实现以下接口（可选）
# GET /api/nutrition/user/{uid} - 获取用户的营养摄入统计（按日期范围）
# GET /api/nutrition/dish/{did} - 获取菜品的营养成分

