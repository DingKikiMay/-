"""
食材API路由
提供获取所有食材列表，供前端下拉框使用
"""
from fastapi import APIRouter, HTTPException
from typing import List
from backend.dao.ingredient_dao import IngredientDAO
from backend.schemas.ingredient_schema import IngredientNameResponse

router = APIRouter()

@router.get("/", response_model=List[IngredientNameResponse])
async def get_ingredients():
    """获取所有食材列表"""
    try:
        return IngredientDAO.get_all_ingredients()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取食材失败: {e}")

