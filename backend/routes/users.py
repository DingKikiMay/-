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
        # 验证用户名是否已存在
        existing_user = UserDAO.get_user_by_username(user.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="用户名已存在")
        
        # 验证角色
        if user.role not in ['admin', 'student']:
            raise HTTPException(status_code=400, detail="角色必须是 'admin' 或 'student'")
        
        with get_db_transaction() as conn:
            # 如果没有提供 uid，会自动生成
            created_uid = UserDAO.create_user(
                conn, 
                uname=user.uname,
                username=user.username,
                password=user.password,
                role=user.role,
                uid=user.uid
            )
            # 在事务内查询创建的用户（使用事务连接）
            created_user = UserDAO.get_user_by_username_in_transaction(conn, user.username)
            if not created_user:
                raise HTTPException(status_code=500, detail="用户创建失败，无法获取创建的用户信息")
            # 返回用户信息（不包含密码）
            return {
                "uid": created_user["uid"],
                "uname": created_user["uname"],
                "username": created_user["username"],
                "role": created_user["role"]
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")


# TODO: 实现更新用户信息接口
# PUT /api/users/{uid} - 更新用户信息

