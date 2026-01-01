"""
菜品API路由
作用：提供菜品相关的API接口
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from uuid import UUID
from backend.dao.dish_dao import DishDAO
from backend.schemas.dish_schema import DishResponse, DishCreate
from backend.middleware.auth import get_current_user

router = APIRouter()


@router.get("/", response_model=List[DishResponse])
async def get_dishes(
    available_only: Optional[bool] = Query(False, description="是否只返回已上架的菜品"),
    current_user: dict = Depends(get_current_user)
):
    """
    获取菜品列表
    GET /api/dishes/?available_only=true
    学生默认只看到已上架的菜品，管理员可以看到所有菜品
    """
    try:
        # 学生默认只看到已上架的菜品
        if current_user["role"] == "student":
            available_only = True
        
        dishes = DishDAO.get_all_dishes(available_only=available_only)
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
async def create_dish(
    dish: DishCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    创建菜品（管理员功能）
    POST /api/dishes/
    """
    from backend.middleware.auth import require_admin
    require_admin(current_user)
    
    try:
        from backend.database import get_db_transaction
        
        # 如果提供了 did，检查菜品是否已存在
        if dish.did:
            existing = DishDAO.get_dish_by_id(dish.did)
            if existing:
                raise HTTPException(status_code=400, detail="菜品ID已存在")
        
        with get_db_transaction() as conn:
            # 创建菜品（如果没有提供 did，会自动生成）
            # 如果提交了食材列表，则校验并准备payload，否则允许空
            ingredients_payload = None
            if dish.ingredients:
                from backend.dao.ingredient_dao import IngredientDAO
                ingredients_payload = []
                for portion in dish.ingredients:
                    # weight 允许为None -> 跳过该行
                    if portion.weight is None:
                        continue
                    ing = IngredientDAO.get_ingredient_by_id(portion.iid)
                    if not ing:
                        raise HTTPException(status_code=400, detail=f"食材不存在: {portion.iid}")
                    ingredients_payload.append({"iid": portion.iid, "weight": float(portion.weight)})
                # 若全部被跳过导致空列表，则仍记为None
                if not ingredients_payload:
                    ingredients_payload = None

            created_dish = DishDAO.create_dish(
                conn,
                dish.dname,
                dish.price,
                ingredients=ingredients_payload,
                available=True,
                did=dish.did
            )
            return created_dish
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建菜品失败: {str(e)}")


@router.put("/{did}/availability")
async def update_dish_availability(
    did: UUID,
    available: bool,
    current_user: dict = Depends(get_current_user)
):
    """
    更新菜品上架/下架状态（管理员功能）
    PUT /api/dishes/{did}/availability?available=true
    """
    from backend.middleware.auth import require_admin
    require_admin(current_user)
    
    try:
        from backend.database import get_db_transaction
        
        # 检查菜品是否存在
        dish = DishDAO.get_dish_by_id(did)
        if not dish:
            raise HTTPException(status_code=404, detail="菜品不存在")
        
        with get_db_transaction() as conn:
            success = DishDAO.update_dish_availability(conn, did, available)
            if not success:
                raise HTTPException(status_code=500, detail="更新菜品状态失败")
            
            # 返回更新后的菜品信息
            updated_dish = DishDAO.get_dish_by_id(did)
            return updated_dish
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新菜品状态失败: {str(e)}")

