"""
菜品API路由
作用：提供菜品相关的API接口
"""
from fastapi import APIRouter, HTTPException
from typing import List
from uuid import UUID
from backend.dao.dish_dao import DishDAO
from backend.schemas.dish_schema import DishResponse, DishCreate

router = APIRouter()


@router.get("/", response_model=List[DishResponse])
async def get_dishes():
    """
    获取菜品列表
    GET /api/dishes/
    """
    try:
        dishes = DishDAO.get_all_dishes()
        return dishes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取菜品列表失败: {str(e)}")


@router.get("/{did}", response_model=DishResponse)
async def get_dish(did: UUID):
    """
    获取菜品详情
    GET /api/dishes/{did}
    """
    dish = DishDAO.get_dish_by_id(did)
    if not dish:
        raise HTTPException(status_code=404, detail="菜品不存在")
    return dish


@router.post("/", response_model=DishResponse, status_code=201)
async def create_dish(dish: DishCreate):
    """
    创建菜品（管理员功能）
    POST /api/dishes/
    """
    try:
        from backend.database import get_db_transaction
        
        # 检查菜品是否已存在
        existing = DishDAO.get_dish_by_id(dish.did)
        if existing:
            raise HTTPException(status_code=400, detail="菜品ID已存在")
        
        with get_db_transaction() as conn:
            # 创建菜品（create_dish会返回创建的菜品信息）
            created_dish = DishDAO.create_dish(conn, dish.did, dish.dname, dish.price)
            return created_dish
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建菜品失败: {str(e)}")

