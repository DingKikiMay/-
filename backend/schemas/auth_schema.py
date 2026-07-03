"""
认证相关的请求/响应模型
"""
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional

class LoginRequest(BaseModel):
    """登录请求模型"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")

class LoginResponse(BaseModel):
    """登录响应模型"""
    access_token: str
    token_type: str = "bearer"
    uid: UUID
    username: str
    uname: str
    role: str

class UserInfo(BaseModel):
    """用户信息模型"""
    uid: UUID
    username: str
    uname: str
    role: str
    
    class Config:
        from_attributes = True

