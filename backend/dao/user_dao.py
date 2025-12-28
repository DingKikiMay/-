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
            cursor.execute(
                "SELECT uid, uname FROM users WHERE uid = %s",
                # python规定单元素元组要加逗号
                (uid,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "uid": result[0],
                    "uname": result[1]
                }
            return None
    
    @staticmethod
    def create_user(conn, uid: UUID, uname: str):
        """
        创建用户
        参数：conn - 数据库连接（事务），uid - 用户ID，uname - 用户名
        """
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO users (uid, uname) VALUES (%s, %s)",
                (uid, uname)
            )
    
    @staticmethod
    def get_all_users() -> List[Dict[str, Any]]:
        """
        获取所有用户
        """
        with get_db_cursor() as cursor:
            cursor.execute("SELECT uid, uname FROM users ORDER BY uname")
            results = cursor.fetchall()
            
            return [
                {
                    "uid": row[0],
                    "uname": row[1]
                }
                for row in results
            ]

