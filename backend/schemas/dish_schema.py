"""
菜品相关的API请求/响应模型
"""
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID


class DishCreate(BaseModel):
    """创建菜品的请求模型"""
    did: Optional[UUID] = Field(None, description="菜品ID（可选，如果不提供则自动生成）")
    dname: str = Field(..., min_length=1, max_length=50, description="菜品名称")
    price: float = Field(..., gt=0, description="价格，必须大于0")


class DishResponse(BaseModel):
    """菜品响应模型"""
    did: UUID
    dname: str
    price: float
    available: Optional[bool] = True  # 是否上架，默认True
    
    class Config:
        from_attributes = True

