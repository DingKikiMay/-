"""
订单业务逻辑层
作用：实现订单相关的业务规则，调用DAO完成数据库操作
原理：处理复杂的业务逻辑，如生成二维码、计算总价等
"""
from typing import Dict, Any, List
from uuid import UUID, uuid4
from datetime import date
from backend.dao.order_dao import OrderDAO
from backend.dao.dish_dao import DishDAO
from backend.dao.user_dao import UserDAO
from backend.utils.qr_generator import generate_qr_code
from backend.database import get_db_transaction

class OrderService:
    """订单服务类"""
    
    @staticmethod
    def create_order(uid: UUID, odate: date, meal_slot: str, items: List[Dict]) -> Dict[str, Any]:
        """
        创建订单（业务逻辑）
        步骤：
        1. 验证用户存在
        2. 验证所有菜品存在并计算总价
        3. 创建订单记录（事务内）
        4. 创建订单项记录（事务内，包含单价）
        5. 生成取餐二维码
        6. 更新订单的二维码字段（事务内）
        
        参数：
        - uid: 用户ID
        - odate: 订单日期
        - meal_slot: 餐次（'lunch' 或 'dinner'）
        - items: 订单项列表，每个项包含 did, qty, note
        
        返回：完整的订单信息
        """
        # 验证餐次
        if meal_slot not in ['lunch', 'dinner']:
            raise ValueError("meal_slot必须是'lunch'或'dinner'")

        # 事务管理：所有数据库修改操作在同一事务中，保证原子性
        with get_db_transaction() as conn:
            # 步骤1 - 验证用户存在
            user = UserDAO.get_user_by_id(uid)
            if not user:
                raise ValueError("用户不存在")
            
            # 步骤2 - 验证所有菜品存在并计算总价
            total_price = 0.0
            dish_prices = {}  # 存储菜品价格，用于订单项
            for item in items:
                dish = DishDAO.get_dish_by_id(item['did'])
                if not dish:
                    raise ValueError(f"菜品 {item['did']} 不存在")
                # 确保价格是 float 类型
                price = float(dish['price']) if dish['price'] else 0.0
                # 存储菜品价格
                dish_prices[item['did']] = price
                # 计算总价
                total_price += price * item['qty']
            
            # 步骤3 - 创建订单（使用事务连接）
            oid = OrderDAO.create_order(conn, uid, odate, meal_slot, status="pending")
            
            # 步骤4 - 创建订单项（使用同一事务连接，包含单价）
            for item in items:
                OrderDAO.create_order_item(
                    conn,
                    oid=oid,
                    did=item['did'],
                    qty=item['qty'],
                    unit_price=float(dish_prices[item['did']]),  # 确保是 float 类型
                    note=item.get('note')
                )
            
            # 注意：二维码在订单确认时生成，不在创建时生成
            
            # 返回完整订单信息（事务内查询，使用同一连接，避免额外连接）
            order = OrderDAO.get_order_by_id(oid, conn)
            if not order:
                raise ValueError("订单创建失败")
            # 使用事务连接获取订单项，避免创建新连接
            order['items'] = OrderDAO.get_order_items(oid, conn)
            order['total_price'] = float(total_price)  # 确保是 float 类型
            
            return order
    
    @staticmethod
    def get_order_detail(oid: UUID) -> Dict[str, Any]:
        """
        获取订单详情（包含订单项和总价）
        """
        
        order = OrderDAO.get_order_by_id(oid)
        if not order:
            raise ValueError("订单不存在")
        
        # 获取订单项
        items = OrderDAO.get_order_items(oid)
        order['items'] = items
        
        # 计算总价（确保所有值都是 float）
        total_price = sum(float(item['unit_price']) * int(item['qty']) for item in items)
        order['total_price'] = float(total_price)
        
        return order
    
    @staticmethod
    def update_order_status(oid: UUID, new_status: str) -> bool:
        """
        更新订单状态
        当订单被确认时，生成二维码（如果还没有）
        """
        # 事务管理
        with get_db_transaction() as conn:
            # 获取当前订单信息（使用同一连接）
            order = OrderDAO.get_order_by_id(oid, conn)
            if not order:
                raise ValueError("订单不存在")
            
            # 验证状态转换是否合法
            valid_transitions = {
                'pending': ['confirmed', 'cancelled'],
                'confirmed': ['served', 'cancelled'],
                'served': [],
                'cancelled': []
            }
            
            current_status = order['status']
            if new_status not in valid_transitions.get(current_status, []):
                raise ValueError(f"不能从 {current_status} 状态转换到 {new_status}")
            
            # 如果订单被确认为confirmed，且还没有二维码，则生成二维码
            if new_status == 'confirmed' and not order.get('pickup_qr'):
                qr_code_uuid = uuid4()
                OrderDAO.update_pickup_qr(conn, oid, qr_code_uuid)
            
            # 更新订单状态
            success = OrderDAO.update_order_status(conn, oid, new_status)
            if not success:
                raise ValueError("订单状态更新失败")
            return success
    
    @staticmethod
    def get_user_orders(uid: UUID) -> List[Dict[str, Any]]:
        """
        获取用户的所有订单
        """
        orders = OrderDAO.get_orders_by_user(uid)
        # 为每个订单添加订单项和总价
        for order in orders:
            items = OrderDAO.get_order_items(order['oid'])
            order['items'] = items
            # 计算总价（确保所有值都是 float）
            total_price = sum(float(item['unit_price']) * int(item['qty']) for item in items)
            order['total_price'] = float(total_price)
        return orders

