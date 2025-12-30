"""
用户相关的API请求/响应模型
"""
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional


class UserCreate(BaseModel):
    """创建用户的请求模型"""
    uid: Optional[UUID] = Field(None, description="用户ID（可选，如果不提供则自动生成）")
    uname: str = Field(..., min_length=1, max_length=50, description="用户显示名称")
    username: str = Field(..., min_length=1, max_length=50, description="登录用户名")
    password: str = Field(..., min_length=1, max_length=255, description="登录密码")
    role: str = Field("student", description="用户角色：'admin' 或 'student'")


class UserResponse(BaseModel):
    """用户响应模型"""
    uid: UUID
    uname: str
    username: str
    role: str
    
    class Config:
        from_attributes = True

