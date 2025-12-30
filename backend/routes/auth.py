"""
认证API路由
作用：提供登录、登出等认证相关接口
"""
from fastapi import APIRouter, HTTPException, status, Depends
from backend.schemas.auth_schema import LoginRequest, LoginResponse, UserInfo
from backend.dao.user_dao import UserDAO
from backend.utils.auth import create_access_token
from backend.middleware.auth import get_current_user, security

router = APIRouter()

@router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """
    用户登录
    POST /api/auth/login
    支持JSON格式（username和password）
    """
    # 查询用户
    user = UserDAO.get_user_by_username(login_data.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 验证密码（简单比较，生产环境应使用bcrypt）
    if user["password"] != login_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 生成token
    token_data = {
        "uid": str(user["uid"]),
        "username": user["username"],
        "role": user["role"]
    }
    access_token = create_access_token(data=token_data)
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        uid=user["uid"],
        username=user["username"],
        uname=user["uname"],
        role=user["role"]
    )

@router.get("/me", response_model=UserInfo)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    获取当前登录用户信息
    GET /api/auth/me
    """
    user = UserDAO.get_user_by_id(current_user["uid"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return UserInfo(
        uid=user["uid"],
        username=user["username"],
        uname=user["uname"],
        role=user["role"]
    )

