# 通用工具函数

import hashlib
import json
import logging
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, Dict, Any

from django.conf import settings
from django.core.cache import cache
from django.db import transaction

logger = logging.getLogger(__name__)


def generate_order_no() -> str:
    """
    生成订单号
    格式：年月日时分秒 + 6 位随机数
    """
    now = datetime.now()
    timestamp = now.strftime('%Y%m%d%H%M%S')
    random_code = ''.join([str(hashlib.md5(f'{timestamp}{i}'.encode()).hexdigest()[0]) for i in range(6)])
    return f"{timestamp}{random_code}"


def calculate_member_price(original_price: Decimal, member_level: str) -> Decimal:
    """
    计算会员价格
    
    Args:
        original_price: 原价
        member_level: 会员等级 (normal, silver, gold, black)
    
    Returns:
        会员折扣后价格
    """
    discount = settings.BUSINESS_CONFIG['member_levels'].get(member_level, {}).get('discount', 1.0)
    return original_price * discount


def calculate_points(consumption_amount: Decimal, member_level: str) -> int:
    """
    计算消费获得的积分
    
    Args:
        consumption_amount: 消费金额
        member_level: 会员等级
    
    Returns:
        获得的积分
    """
    base_points = int(consumption_amount * settings.BUSINESS_CONFIG['points_per_yuan'])
    multiplier = settings.BUSINESS_CONFIG['member_levels'].get(member_level, {}).get('growth_multiplier', 1.0)
    return int(base_points * multiplier)


def points_to_currency(points: int) -> Decimal:
    """
    积分抵扣金额
    
    Args:
        points: 积分数量
    
    Returns:
        可抵扣的金额
    """
    return Decimal(points) * Decimal(settings.BUSINESS_CONFIG['points_value'])


def get_cache_key(prefix: str, *args) -> str:
    """
    生成缓存键
    
    Args:
        prefix: 前缀
        *args: 参数
    
    Returns:
        完整的缓存键
    """
    key_parts = [prefix] + [str(arg) for arg in args]
    return ':'.join(key_parts)


def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """
    格式化日期时间
    
    Args:
        dt: 日期时间对象
        format_str: 格式字符串
    
    Returns:
        格式化后的字符串
    """
    if not dt:
        return ''
    return dt.strftime(format_str)


def parse_datetime(date_str: str, format_str: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
    """
    解析日期时间字符串
    
    Args:
        date_str: 日期时间字符串
        format_str: 格式字符串
    
    Returns:
        日期时间对象
    """
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, format_str)
    except ValueError:
        return None


def decimal_to_float(value: Decimal) -> float:
    """
    Decimal 转 float
    
    Args:
        value: Decimal 对象
    
    Returns:
        float 值
    """
    if value is None:
        return 0.0
    return float(value)


def generate_signature(params: Dict[str, Any], secret_key: str) -> str:
    """
    生成签名（用于支付等场景）
    
    Args:
        params: 参数字典
        secret_key: 密钥
    
    Returns:
        签名结果（MD5）
    """
    # 按 key 排序
    sorted_params = sorted(params.items())
    
    # 拼接字符串
    sign_string = '&'.join([f'{k}={v}' for k, v in sorted_params if v is not None])
    sign_string += f'&key={secret_key}'
    
    # MD5 加密
    signature = hashlib.md5(sign_string.encode('utf-8')).hexdigest().upper()
    return signature


def verify_signature(params: Dict[str, Any], signature: str, secret_key: str) -> bool:
    """
    验证签名
    
    Args:
        params: 参数字典
        signature: 签名值
        secret_key: 密钥
    
    Returns:
        是否验证通过
    """
    calculated_signature = generate_signature(params, secret_key)
    return calculated_signature == signature


@transaction.atomic
def atomic_operation(func):
    """
    原子操作装饰器
    确保数据库操作的原子性
    """
    from functools import wraps
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        with transaction.atomic():
            return func(*args, **kwargs)
    return wrapper


def response_success(data=None, message='操作成功', code=200):
    """
    成功响应格式
    
    Args:
        data: 返回数据
        message: 提示信息
        code: 状态码
    
    Returns:
        Response 字典
    """
    return {
        'code': code,
        'message': message,
        'data': data if data is not None else {}
    }


def response_error(message='操作失败', code=400, data=None):
    """
    错误响应格式
    
    Args:
        message: 错误信息
        code: 状态码
        data: 返回数据
    
    Returns:
        Response 字典
    """
    return {
        'code': code,
        'message': message,
        'data': data if data is not None else {}
    }
