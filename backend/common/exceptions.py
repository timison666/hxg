"""
自定义异常处理
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException, PermissionDenied, NotFound
from django.db.utils import IntegrityError
from django.core.exceptions import ObjectDoesNotExist

import logging

logger = logging.getLogger(__name__)


class BusinessException(APIException):
    """业务异常"""
    status_code = 400
    default_detail = '业务处理失败'
    default_code = 'business_error'


class PaymentException(APIException):
    """支付异常"""
    status_code = 400
    default_detail = '支付处理失败'
    default_code = 'payment_error'


class DeviceException(APIException):
    """设备异常"""
    status_code = 500
    default_detail = '设备操作失败'
    default_code = 'device_error'


def custom_exception_handler(exc, context):
    """
    自定义异常处理器
    
    Args:
        exc: 异常对象
        context: 上下文
    
    Returns:
        Response 对象
    """
    # 调用 DRF 默认的异常处理器
    response = exception_handler(exc, context)
    
    if response is not None:
        # 记录异常日志
        logger.error(f'API Exception: {exc}', exc_info=True)
        
        # 统一错误响应格式
        if isinstance(exc, PermissionDenied):
            response.data = {
                'code': 403,
                'message': '权限不足',
                'data': {}
            }
        elif isinstance(exc, NotFound):
            response.data = {
                'code': 404,
                'message': '资源不存在',
                'data': {}
            }
        elif isinstance(exc, IntegrityError):
            response.data = {
                'code': 400,
                'message': '数据完整性错误',
                'data': {}
            }
        elif isinstance(exc, ObjectDoesNotExist):
            response.data = {
                'code': 404,
                'message': '对象不存在',
                'data': {}
            }
        elif isinstance(exc, (BusinessException, PaymentException, DeviceException)):
            response.data = {
                'code': exc.status_code,
                'message': str(exc.detail),
                'data': {}
            }
        else:
            # 其他异常
            response.data = {
                'code': response.status_code,
                'message': str(response.data.get('detail', '服务器内部错误')),
                'data': {}
            }
    else:
        # 非 DRF 异常
        logger.error(f'Unhandled exception: {exc}', exc_info=True)
        
        from rest_framework.response import Response
        
        # 返回友好的错误信息
        error_message = str(exc)
        if not error_message or error_message == '':
            error_message = '服务器内部错误，请稍后重试'
        
        response = Response(
            data={
                'code': 500,
                'message': error_message,
                'data': {}
            },
            status=500
        )
    
    return response
