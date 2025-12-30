"""
用户数据访问层
TODO: 实现用户相关的数据库操作
"""
from typing import Optional, Dict, Any,List
from uuid import UUID
from backend.database import get_db_cursor


class UserDAO:
    """用户数据访问对象"""
    
    @staticmethod
    def get_user_by_id(uid: UUID) -> Optional[Dict[str, Any]]:
        """
        根据用户ID查询用户
        """
        with get_db_cursor() as cursor:
            # psycopg2 已注册 UUID 适配器，可以直接使用 UUID 对象
            cursor.execute(
                "SELECT uid, uname, username, role FROM users WHERE uid = %s",
                (uid,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "uid": result[0],
                    "uname": result[1],
                    "username": result[2],
                    "role": result[3]
                }
            return None
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
        """
        根据用户名查询用户（用于登录）
        """
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT uid, uname, username, password, role FROM users WHERE username = %s",
                (username,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "uid": result[0],
                    "uname": result[1],
                    "username": result[2],
                    "password": result[3],
                    "role": result[4]
                }
            return None
    
    @staticmethod
    def create_user(conn, uname: str, username: str, password: str, role: str = "student", uid: UUID = None) -> UUID:
        """
        创建用户
        参数：conn - 数据库连接（事务），uname - 用户显示名称，username - 登录用户名，password - 登录密码，role - 用户角色，uid - 用户ID（可选，如果不提供则自动生成）
        返回：创建的用户ID
        """
        from uuid import uuid4
        
        # 如果没有提供 uid，则自动生成
        if uid is None:
            uid = uuid4()
        
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO users (uid, uname, username, password, role) VALUES (%s, %s, %s, %s, %s)",
                (uid, uname, username, password, role)
            )
        
        return uid
    
    @staticmethod
    def get_user_by_username_in_transaction(conn, username: str) -> Optional[Dict[str, Any]]:
        """
        在事务内根据用户名查询用户（使用事务连接）
        参数：conn - 数据库连接（事务），username - 登录用户名
        返回：用户信息字典，如果不存在返回None
        """
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT uid, uname, username, password, role FROM users WHERE username = %s",
                (username,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "uid": result[0],
                    "uname": result[1],
                    "username": result[2],
                    "password": result[3],
                    "role": result[4]
                }
            return None
    
    @staticmethod
    def get_all_users() -> List[Dict[str, Any]]:
        """
        获取所有用户
        """
        with get_db_cursor() as cursor:
            cursor.execute("SELECT uid, uname, username, role FROM users ORDER BY uname")
            results = cursor.fetchall()
            
            return [
                {
                    "uid": row[0],
                    "uname": row[1],
                    "username": row[2],
                    "role": row[3]
                }
                for row in results
            ]

