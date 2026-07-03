"""
订单相关的API请求/响应模型
作用：定义API接口的数据格式，FastAPI自动验证请求数据
原理：使用Pydantic模型，自动进行类型检查和数据验证
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date, datetime
from uuid import UUID


class OrderItemCreate(BaseModel):
    """创建订单时的订单项模型"""
    did: UUID = Field(..., description="菜品ID")
    qty: int = Field(..., gt=0, description="数量，必须大于0")
    note: Optional[str] = Field(None, description="备注")


class OrderItemResponse(BaseModel):
    """订单项响应模型"""
    oid: UUID
    did: UUID
    qty: int
    note: Optional[str] = None
    unit_price: float  # 单价
    
    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    """创建订单的请求模型"""
    uid: UUID = Field(..., description="用户ID")
    odate: date = Field(..., description="订单日期")
    meal_slot: str = Field(..., description="餐次：'lunch' 或 'dinner'")
    items: List[OrderItemCreate] = Field(..., min_items=1, description="订单项列表")
    
    @classmethod
    def validate_meal_slot(cls, v):
        """验证餐次字段"""
        if v not in ['lunch', 'dinner']:
            raise ValueError("meal_slot必须是'lunch'或'dinner'")
        return v


class OrderResponse(BaseModel):
    """订单响应模型"""
    oid: UUID
    uid: UUID
    odate: date
    meal_slot: str  # 'lunch' 或 'dinner'
    status: str
    pickup_qr: Optional[UUID]
    created_at: Optional[datetime] = None
    items: Optional[List[OrderItemResponse]] = None  # 订单项列表（可选）
    total_price: Optional[float] = None  # 订单总价（可选）
    
    class Config:
        from_attributes = True  # 允许从ORM对象转换


class OrderUpdate(BaseModel):
    """更新订单的请求模型"""
    status: Optional[str] = Field(None, description="订单状态")
    # TODO: 添加其他可更新字段

