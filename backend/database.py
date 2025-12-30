"""
数据库连接管理模块
作用：管理数据库连接池，提供获取连接的函数
原理：使用psycopg2的连接池，复用数据库连接以提高性能
"""
import psycopg2
from psycopg2 import pool
from psycopg2.extras import register_uuid
from contextlib import contextmanager
from typing import Generator, Optional
from backend.config import settings

# 注册 UUID 适配器，使 psycopg2 能够处理 Python UUID 对象
register_uuid()


# 全局连接池（单例模式）
_connection_pool: Optional[pool.ThreadedConnectionPool] = None


def init_db_pool():
    """
    初始化数据库连接池
    原理：创建一组数据库连接，保存在内存中，需要时取出使用
    """
    global _connection_pool
    
    # TODO: 使用psycopg2.pool.ThreadedConnectionPool创建连接池
    # 参数：
    #   minconn: 最小连接数（如1）
    #   maxconn: 最大连接数（如10）
    #   host, port, database, user, password: 从settings获取
    # 
    # 提示：参考psycopg2文档
    # https://www.psycopg.org/docs/pool.html
    
    if _connection_pool is None:
        _connection_pool = pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=10,
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            database=settings.DB_NAME,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD
        )
    
    return _connection_pool


def get_db_connection():
    """
    从连接池获取一个数据库连接
    返回：psycopg2连接对象
    """
    if _connection_pool is None:
        init_db_pool()
    
    # TODO: 从连接池获取连接
    # 提示：使用getconn()方法
    return _connection_pool.getconn()


def return_db_connection(conn):
    """
    将连接归还到连接池
    """
    if _connection_pool:
        # TODO: 将连接归还到连接池
        # 提示：使用putconn()方法
        _connection_pool.putconn(conn)

# 每调用一次，相当于从连接池再取一个连接，使用后自动关闭，无法实现事务管理（不适用于创建订单和订单项）
@contextmanager
def get_db_cursor() -> Generator:
    """
    上下文管理器：自动获取连接和游标，使用后自动关闭
    用法：
        with get_db_cursor() as cursor:
            cursor.execute("SELECT * FROM users")
            result = cursor.fetchall()
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        yield cursor
        conn.commit()  # 提交事务
    except Exception as e:
        if conn:
            conn.rollback()  # 出错时回滚
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn:
            return_db_connection(conn)

# 用于事务管理
@contextmanager
def get_db_transaction() -> Generator:
    """
    事务级数据库连接上下文
    特点：
    - 整个 with 块 = 一个事务
    - 成功：commit
    - 异常：rollback
    - 传出conn而不是cursor，用于事务管理
    """
    conn = None
    try:
        conn = get_db_connection()
        yield conn
        conn.commit()  # 提交事务
    except Exception as e:
        if conn:
            conn.rollback()  # 出错时回滚
        raise e
    finally:
        if conn:
            return_db_connection(conn)

def close_db_pool():
    """关闭所有数据库连接"""
    global _connection_pool
    if _connection_pool:
        _connection_pool.closeall()
        _connection_pool = None

