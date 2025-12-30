"""
营养分析API路由
作用：提供营养分析相关的API接口
"""
from fastapi import APIRouter, HTTPException, Depends
from uuid import UUID
from backend.services.nutrition_service import NutritionService
from backend.middleware.auth import get_current_user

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


# 备料预测路由（仅管理员）
@router.get("/preparation")
async def get_preparation_prediction(
    days: int = 7,
    current_user: dict = Depends(get_current_user)
):
    """
    获取未来N天的备料预测（仅管理员）
    GET /api/nutrition/preparation?days=7
    
    参数：
    days - 预测天数（默认7天）
    
    返回：备料清单
    """
    # 检查管理员权限
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="需要管理员权限"
        )
    
    try:
        from backend.services.preparation_service import PreparationService
        result = PreparationService.predict_preparation(days)
        # 确保返回格式正确
        if result is None:
            result = []
        return {"days": days, "ingredients": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"备料预测失败: {str(e)}")


@router.get("/user/daily")
async def get_user_daily_nutrition(
    date: str = None,
    current_user: dict = Depends(get_current_user)
):
    """
    获取用户某一天的营养摄入分析报告
    GET /api/nutrition/user/daily?date=2024-01-01
    
    参数：
    date - 日期（YYYY-MM-DD格式），如果为空则使用今天
    
    返回：用户当天的营养摄入分析报告
    """
    try:
        from backend.services.nutrition_service import NutritionService
        
        # 处理日期参数：直接传递字符串，服务层会处理
        result = NutritionService.analyze_user_daily_nutrition(
            current_user["uid"], 
            date  # 传递字符串或None
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"日期格式错误: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"营养分析失败: {str(e)}")


# TODO: 实现以下接口（可选）
# GET /api/nutrition/dish/{did} - 获取菜品的营养成分

