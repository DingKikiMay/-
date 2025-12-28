"""
订单API路由
作用：定义订单相关的HTTP接口
原理：FastAPI路由装饰器将URL映射到处理函数
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from uuid import UUID
from backend.schemas.order_schema import OrderCreate, OrderResponse, OrderUpdate
from backend.services.order_service import OrderService

# 创建路由实例
router = APIRouter()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(order_data: OrderCreate):
    """
    创建订单
    POST /api/orders/
    请求体：OrderCreate模型
    返回：创建的订单信息
    """
    try:
        # 将Pydantic模型转换为字典
        order_dict = order_data.model_dump()
        result = OrderService.create_order(
            uid=order_dict['uid'],
            odate=order_dict['odate'],
            otime=order_dict['otime'],
            items=order_dict['items']
        )
        return result
    except ValueError as e:
        # 业务逻辑错误，返回400
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # 其他错误，返回500
        raise HTTPException(status_code=500, detail=f"创建订单失败: {str(e)}")


@router.get("/{oid}", response_model=OrderResponse)
async def get_order(oid: UUID):
    """
    获取订单详情
    GET /api/orders/{oid}
    """
    try:
        order = OrderService.get_order_detail(oid)
        return order
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{oid}/status")
async def update_order_status(oid: UUID, order_update: OrderUpdate):
    """
    更新订单状态
    PUT /api/orders/{oid}/status
    """
    try:
        if not order_update.status:
            raise HTTPException(status_code=400, detail="必须提供status字段")
        
        success = OrderService.update_order_status(oid, order_update.status)
        if not success:
            raise HTTPException(status_code=409, detail="订单状态更新失败，可能已被其他请求修改")
        
        return {"message": "订单状态更新成功"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/user/{uid}", response_model=List[OrderResponse])
async def get_user_orders(uid: UUID):
    """
    获取用户的所有订单
    GET /api/orders/user/{uid}
    """
    try:
        orders = OrderService.get_user_orders(uid)
        return orders
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户订单失败: {str(e)}")

