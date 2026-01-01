"""
FastAPI应用主入口
作用：创建FastAPI应用，注册路由，启动服务器
原理：FastAPI接收HTTP请求，路由到对应的处理函数，返回JSON响应
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# 导入数据库模块以注册 UUID 适配器
import backend.database
from backend.database import init_db_pool, close_db_pool
from backend.routes import users, dishes, orders, nutrition, auth, ingredients

# 创建FastAPI应用实例
app = FastAPI(
    title="校园食堂智慧预订与营养分析系统API",
    description="提供点餐、预订、营养分析等功能",
    version="1.0.0"
)

# 配置CORS（跨域资源共享），允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 应用启动时初始化数据库连接池
@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    init_db_pool()
    print("数据库连接池已初始化")


# 应用关闭时关闭数据库连接
@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    close_db_pool()
    print("数据库连接池已关闭")


# 注册路由（将URL路径映射到处理函数）
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(dishes.router, prefix="/api/dishes", tags=["菜品"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单"])
app.include_router(nutrition.router, prefix="/api/nutrition", tags=["营养分析"])
app.include_router(ingredients.router, prefix="/api/ingredients", tags=["食材"])


# 根路径，用于健康检查
@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "校园食堂智慧预订与营养分析系统API",
        "version": "1.0.0",
        "docs": "/docs"  # FastAPI自动生成的API文档
    }


# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查，用于监控系统状态"""
    # TODO: 可以添加数据库连接检查
    return {"status": "healthy"}


# 运行服务器（开发环境）
if __name__ == "__main__":
    import uvicorn
    from backend.config import settings
    
    # uvicorn是ASGI服务器，用于运行FastAPI应用
    uvicorn.run(
        "backend.main:app",  # 应用位置
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG  # 开发模式：代码修改自动重启
    )

