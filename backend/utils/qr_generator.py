"""
二维码生成工具
作用：为订单生成取餐二维码
原理：使用qrcode库生成二维码图片，保存到文件或返回base64编码
"""
from uuid import UUID
import qrcode
from io import BytesIO
import base64


def generate_qr_code(order_id: UUID, order_info: str = None) -> str:
    """
    生成订单二维码
    参数：订单ID、订单信息（可选）
    返回：base64编码的二维码图片
    """
    # TODO: 使用qrcode生成二维码
    # 1. 创建QRCode实例
    # 2. 添加数据（订单ID或订单信息）
    # 3. 生成图片
    # 4. 转换为base64字符串返回
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # 二维码内容：订单ID
    qr.add_data(str(order_id))
    qr.make(fit=True)
    
    # 生成图片
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 转换为base64
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return img_str


def save_qr_code_to_file(order_id: UUID, filepath: str):
    """
    将二维码保存到文件
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(str(order_id))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filepath)

