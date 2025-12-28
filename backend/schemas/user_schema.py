"""
用户相关的API请求/响应模型
"""
from pydantic import BaseModel, Field
from uuid import UUID


class UserCreate(BaseModel):
    """创建用户的请求模型"""
    uid: UUID = Field(..., description="用户ID")
    uname: str = Field(..., min_length=1, max_length=50, description="用户名")


class UserResponse(BaseModel):
    """用户响应模型"""
    uid: UUID
    uname: str
    
    class Config:
        from_attributes = True

