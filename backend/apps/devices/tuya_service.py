"""
涂鸦智能 IoT 平台服务封装
"""
import hashlib
import hmac
import json
import time
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class TuyaIoTService:
    """
    涂鸦智能 IoT 云服务
    
    文档参考：https://developer.tuya.com/cn/docs/iot/api-reference
    """
    
    def __init__(self):
        self.access_id = settings.TUYA_CONFIG.get('access_id', '')
        self.access_secret = settings.TUYA_CONFIG.get('access_secret', '')
        
        # API 端点（中国区）
        self.base_url = 'https://openapi.tuyacn.com'
        # self.base_url = 'https://openapi.tuyaus.com'  # 美区
        # self.base_url = 'https://openapi.tuyaeu.com'  # 欧區
        
        # API 版本
        self.api_version = '1.0'
        
        # Token 缓存
        self._token = None
        self._token_expire_time = 0
    
    def _generate_signature(self, method: str, path: str, 
                           headers: Dict[str, str], 
                           params: Optional[Dict] = None) -> str:
        """
        生成签名
        
        Args:
            method: HTTP 方法 (GET/POST/PUT/DELETE)
            path: URL 路径
            headers: 请求头
            params: 查询参数
            
        Returns:
            签名字符串
        """
        # 拼接签名字符串
        sign_url = f"{method}\n"
        sign_url += f"{headers.get('Content-MD5', '')}\n"
        sign_url += f"{headers.get('Content-Type', '')}\n"
        sign_url += f"{headers.get('t', '')}\n"
        
        # 添加签名头
        sign_headers = ":\n".join([
            f"{key}:{value}" 
            for key, value in sorted(headers.items()) 
            if key.startswith("signheader")
        ])
        
        if sign_headers:
            sign_url += f"{sign_headers}:\n"
        
        sign_url += path
        
        # 添加查询参数
        if params:
            query_string = "&".join([f"{k}={v}" for k, v in sorted(params.items())])
            sign_url += f"?{query_string}"
        
        # HMAC-SHA256 加密
        signature = hmac.new(
            self.access_secret.encode('utf-8'),
            sign_url.encode('utf-8'),
            hashlib.sha256
        ).hexdigest().upper()
        
        return signature
    
    def _get_token(self) -> Optional[str]:
        """
        获取访问 Token（带缓存）
        
        Returns:
            Token 字符串
        """
        # 检查缓存
        current_time = time.time()
        if self._token and current_time < self._token_expire_time:
            return self._token
        
        try:
            # 生成签名
            t = str(int(time.time() * 1000))
            nonce = self._generate_nonce()
            
            headers = {
                't': t,
                'SignMethod': 'HMAC-SHA256',
                'client_id': self.access_id,
                'signheader-content-type': 'application/json',
            }
            
            signature = self._generate_signature('GET', '/v1.0/token', headers)
            headers['sign'] = signature
            
            # 请求 Token
            response = requests.get(
                f'{self.base_url}/v1.0/token',
                headers=headers,
                timeout=10
            )
            
            result = response.json()
            
            if result.get('success'):
                data = result.get('result', {})
                self._token = data.get('access_token')
                expire_in = data.get('expire_time', 7200) - 300
                self._token_expire_time = current_time + expire_in
                
                # 写入缓存
                cache.set('tuya_token', self._token, expire_in)
                
                logger.info(f'获取涂鸦 Token 成功')
                return self._token
            else:
                logger.error(f'获取涂鸦 Token 失败：{result}')
                return None
                
        except Exception as e:
            logger.error(f'获取涂鸦 Token 异常：{e}', exc_info=True)
            return None
    
    def _generate_nonce(self) -> str:
        """生成随机数"""
        import uuid
        return str(uuid.uuid4()).replace('-', '')
    
    def _request(self, method: str, path: str, 
                 data: Optional[Dict] = None,
                 params: Optional[Dict] = None) -> Optional[Dict]:
        """
        通用请求方法
        
        Args:
            method: HTTP 方法
            path: URL 路径
            data: 请求体数据
            params: 查询参数
            
        Returns:
            响应结果
        """
        try:
            token = self._get_token()
            if not token:
                logger.error('无法获取涂鸦 Token')
                return None
            
            url = f'{self.base_url}{path}'
            
            # 生成请求头
            t = str(int(time.time() * 1000))
            nonce = self._generate_nonce()
            content_type = 'application/json'
            content_md5 = ''
            
            if data:
                import base64
                body = json.dumps(data).encode('utf-8')
                content_md5 = base64.b64encode(
                    hashlib.md5(body).digest()
                ).decode('utf-8')
            
            headers = {
                't': t,
                'nonce': nonce,
                'client_id': self.access_id,
                'sign': '',  # 稍后计算
                'SignMethod': 'HMAC-SHA256',
                'Content-Type': content_type,
                'Content-MD5': content_md5,
                'access_token': token,
            }
            
            # 计算签名
            signature = self._generate_signature(method, path, headers, params)
            headers['sign'] = signature
            
            # 发送请求
            if method.upper() == 'GET':
                response = requests.get(url, params=params, headers=headers, timeout=10)
            elif method.upper() == 'POST':
                response = requests.post(url, json=data, params=params, 
                                       headers=headers, timeout=10)
            elif method.upper() == 'PUT':
                response = requests.put(url, json=data, params=params, 
                                      headers=headers, timeout=10)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, params=params, headers=headers, timeout=10)
            else:
                logger.error(f'不支持的 HTTP 方法：{method}')
                return None
            
            result = response.json()
            
            if result.get('success'):
                return result.get('result')
            else:
                logger.error(f'涂鸦 API 请求失败：{method} {path}, 结果：{result}')
                return None
                
        except Exception as e:
            logger.error(f'涂鸦 API 请求异常：{method} {path}, 错误：{e}', exc_info=True)
            return None
    
    def get_device_info(self, device_id: str) -> Optional[Dict]:
        """
        获取设备信息
        
        Args:
            device_id: 设备 ID
            
        Returns:
            设备信息
        """
        path = f'/v1.0/devices/{device_id}'
        return self._request('GET', path)
    
    def get_device_specification(self, device_id: str) -> Optional[Dict]:
        """
        获取设备规格（支持的功能点）
        
        Args:
            device_id: 设备 ID
            
        Returns:
            设备规格信息
        """
        path = f'/v1.0/devices/{device_id}/specifications'
        return self._request('GET', path)
    
    def control_device(self, device_id: str, commands: List[Dict]) -> Dict:
        """
        控制设备
        
        Args:
            device_id: 设备 ID
            commands: 指令列表，如：
                     [{'code': 'switch_1', 'value': True},
                      {'code': 'switch_2', 'value': False}]
            
        Returns:
            操作结果：{'success': bool, 'message': str}
        """
        try:
            path = f'/v1.0/devices/{device_id}/commands'
            data = {'commands': commands}
            
            result = self._request('POST', path, data)
            
            if result is not None:
                logger.info(f'涂鸦设备控制成功：设备={device_id}, 指令={commands}')
                return {
                    'success': True,
                    'message': '控制成功',
                }
            else:
                logger.error(f'涂鸦设备控制失败：设备={device_id}')
                return {
                    'success': False,
                    'message': '控制失败，请稍后重试',
                }
                
        except Exception as e:
            logger.error(f'涂鸦设备控制异常：{e}', exc_info=True)
            return {
                'success': False,
                'message': f'控制异常：{str(e)}',
            }
    
    def turn_on_device(self, device_id: str, channel: int = 1) -> Dict:
        """
        开启设备
        
        Args:
            device_id: 设备 ID
            channel: 通道号（1-4）
            
        Returns:
            操作结果
        """
        code = f'switch_{channel}'
        return self.control_device(device_id, [{'code': code, 'value': True}])
    
    def turn_off_device(self, device_id: str, channel: int = 1) -> Dict:
        """
        关闭设备
        
        Args:
            device_id: 设备 ID
            channel: 通道号（1-4）
            
        Returns:
            操作结果
        """
        code = f'switch_{channel}'
        return self.control_device(device_id, [{'code': code, 'value': False}])
    
    def get_device_status(self, device_id: str) -> Optional[Dict]:
        """
        获取设备状态
        
        Args:
            device_id: 设备 ID
            
        Returns:
            设备状态信息
        """
        path = f'/v1.0/devices/{device_id}/status'
        return self._request('GET', path)
    
    def set_timer(self, device_id: str, timer_id: str, 
                  loops: str = '', time: str = '', 
                  status: str = 'open') -> Dict:
        """
        设置定时任务
        
        Args:
            device_id: 设备 ID
            timer_id: 定时器 ID
            loops: 循环模式（如："0000000"表示不重复）
            time: 时间（HH:mm 格式）
            status: 动作（open/close）
            
        Returns:
            操作结果
        """
        try:
            path = f'/v1.0/devices/{device_id}/timers/{timer_id}'
            data = {
                'loops': loops,
                'time': time,
                'status': status,
            }
            
            result = self._request('PUT', path, data)
            
            if result is not None:
                logger.info(f'涂鸦定时任务设置成功：设备={device_id}')
                return {'success': True, 'message': '设置成功'}
            else:
                return {'success': False, 'message': '设置失败'}
                
        except Exception as e:
            logger.error(f'涂鸦定时任务设置异常：{e}', exc_info=True)
            return {'success': False, 'message': f'设置异常：{str(e)}'}
    
    def get_user_devices(self, uid: str) -> Optional[List[Dict]]:
        """
        获取用户下的设备列表
        
        Args:
            uid: 用户 ID
            
        Returns:
            设备列表
        """
        path = f'/v1.0/users/{uid}/devices'
        return self._request('GET', path)


# 全局单例
tuya_service = TuyaIoTService()
