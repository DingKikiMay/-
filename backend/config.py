"""
配置文件模块
作用：从环境变量读取配置信息（数据库连接等）
原理：使用python-dotenv读取.env文件，避免硬编码敏感信息
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类，自动从环境变量读取配置"""
    
    # 数据库配置
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "campus_cafeteria"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = ""
    
    # 应用配置
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"  # 从.env文件读取
        env_file_encoding = "utf-8"


# 创建全局配置实例
settings = Settings()


def get_db_connection_string() -> str:
    """
    生成数据库连接字符串
    格式：postgresql://用户名:密码@主机:端口/数据库名
    """
    # TODO: 根据settings中的配置，拼接连接字符串
    # 提示：使用f-string格式化
    return f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

