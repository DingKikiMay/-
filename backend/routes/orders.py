"""
订单API路由
作用：定义订单相关的HTTP接口
原理：FastAPI路由装饰器将URL映射到处理函数
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from uuid import UUID
from backend.schemas.order_schema import OrderCreate, OrderResponse, OrderUpdate
from backend.services.order_service import OrderService
from backend.middleware.auth import get_current_user

# 创建路由实例
router = APIRouter()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    创建订单（学生功能）
    POST /api/orders/
    请求体：OrderCreate模型
    返回：创建的订单信息
    """
    # 学生只能为自己创建订单
    # 需要比较 UUID，确保类型一致
    current_uid = current_user["uid"]
    order_uid = order_data.uid
    if current_user["role"] == "student" and str(order_uid) != str(current_uid):
        raise HTTPException(status_code=403, detail="学生只能为自己创建订单")
    
    try:
        # 将Pydantic模型转换为字典
        order_dict = order_data.model_dump()
        result = OrderService.create_order(
            uid=order_dict['uid'],
            odate=order_dict['odate'],
            meal_slot=order_dict['meal_slot'],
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
async def get_order(
    oid: UUID,
    current_user: dict = Depends(get_current_user)
):
    """
    获取订单详情
    GET /api/orders/{oid}
    需要认证，学生只能查看自己的订单
    """
    try:
        order = OrderService.get_order_detail(oid)
        # 学生只能查看自己的订单
        if current_user["role"] == "student" and str(order["uid"]) != str(current_user["uid"]):
            raise HTTPException(status_code=403, detail="只能查看自己的订单")
        return order
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{oid}/status")
async def update_order_status(
    oid: UUID, 
    order_update: OrderUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    更新订单状态
    PUT /api/orders/{oid}/status
    学生只能取消自己的订单，管理员可以更新任何订单状态
    """
    try:
        if not order_update.status:
            raise HTTPException(status_code=400, detail="必须提供status字段")
        
        # 如果是学生，只能取消自己的订单
        if current_user["role"] == "student":
            order = OrderService.get_order_detail(oid)
            if str(order["uid"]) != str(current_user["uid"]):
                raise HTTPException(status_code=403, detail="只能修改自己的订单")
            # 学生只能取消订单
            if order_update.status != "cancelled":
                raise HTTPException(status_code=403, detail="学生只能取消订单")
        
        success = OrderService.update_order_status(oid, order_update.status)
        if not success:
            raise HTTPException(status_code=409, detail="订单状态更新失败，可能已被其他请求修改")
        
        return {"message": "订单状态更新成功"}
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/user/{uid}", response_model=List[OrderResponse])
async def get_user_orders(
    uid: UUID,
    current_user: dict = Depends(get_current_user)
):
    """
    获取用户的所有订单
    GET /api/orders/user/{uid}
    学生只能查看自己的订单，管理员可以查看所有订单
    """
    # 学生只能查看自己的订单
    if current_user["role"] == "student" and str(uid) != str(current_user["uid"]):
        raise HTTPException(status_code=403, detail="只能查看自己的订单")
    
    try:
        orders = OrderService.get_user_orders(uid)
        return orders
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户订单失败: {str(e)}")


@router.get("/admin/list", response_model=List[OrderResponse])
async def get_all_orders(
    status: str = None,
    current_user: dict = Depends(get_current_user)
):
    """
    获取所有订单（管理员功能）
    GET /api/orders/admin/list?status=pending
    支持按状态过滤
    """
    from backend.middleware.auth import require_admin
    require_admin(current_user)
    
    try:
        from backend.dao.order_dao import OrderDAO
        from datetime import date, timedelta
        
        # 获取最近30天的订单（可以根据需要调整）
        start_date = date.today() - timedelta(days=30)
        end_date = date.today() + timedelta(days=30)
        
        orders = OrderDAO.get_orders_by_date_range(start_date, end_date, status_filter=status)
        
        # 为每个订单添加订单项和总价
        for order in orders:
            items = OrderDAO.get_order_items(order['oid'])
            order['items'] = items
            total_price = sum(float(item['unit_price']) * int(item['qty']) for item in items)
            order['total_price'] = float(total_price)
        
        return orders
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取订单列表失败: {str(e)}")


@router.get("/{oid}/qr-code")
async def get_order_qr_code(
    oid: UUID,
    current_user: dict = Depends(get_current_user)
):
    """
    获取订单的取餐二维码
    GET /api/orders/{oid}/qr-code
    需要认证，学生只能查看自己的订单二维码
    """
    try:
        order = OrderService.get_order_detail(oid)
        # 学生只能查看自己的订单二维码
        if current_user["role"] == "student" and str(order["uid"]) != str(current_user["uid"]):
            raise HTTPException(status_code=403, detail="只能查看自己的订单二维码")
        
        # 检查订单是否已确认或已完成
        if order["status"] not in ["confirmed", "served"]:
            raise HTTPException(status_code=400, detail="订单尚未确认，无法生成二维码")
        
        # 检查是否有二维码
        if not order.get("pickup_qr"):
            raise HTTPException(status_code=404, detail="订单二维码不存在")
        
        # 生成二维码图片（base64编码）
        from backend.utils.qr_generator import generate_qr_code
        qr_image_base64 = generate_qr_code(order["pickup_qr"])
        
        return {
            "qr_code": qr_image_base64,
            "order_id": str(oid),
            "status": order["status"]
        }
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成二维码失败: {str(e)}")

