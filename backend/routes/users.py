"""
用户API路由
作用：提供用户相关的API接口
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from uuid import UUID
from backend.dao.user_dao import UserDAO
from backend.schemas.user_schema import UserCreate, UserResponse
from backend.database import get_db_transaction
router = APIRouter()


@router.get("/", response_model=List[UserResponse])
async def get_users():
    """
    获取用户列表
    GET /api/users/
    """
    try:
        users = UserDAO.get_all_users()
        return users
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")


@router.get("/{uid}", response_model=UserResponse)
async def get_user(uid: UUID):
    """
    获取用户详情
    GET /api/users/{uid}
    """
    user = UserDAO.get_user_by_id(uid)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """
    创建用户
    POST /api/users/
    """
    try:
        with get_db_transaction() as conn:
            UserDAO.create_user(conn, user.uid, user.uname)
            # 返回创建的用户
            return UserDAO.get_user_by_id(user.uid)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")


# TODO: 实现更新用户信息接口
# PUT /api/users/{uid} - 更新用户信息

