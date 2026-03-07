"""
通通锁 SDK 服务封装
"""
import hashlib
import json
import time
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class TongtongLockService:
    """
    通通锁设备服务类
    
    文档参考：https://www.tongtong.ai/developer
    """
    
    def __init__(self):
        self.app_key = settings.TONGTONG_CONFIG.get('app_key', '')
        self.app_secret = settings.TONGTONG_CONFIG.get('app_secret', '')
        self.base_url = 'https://api.tongtong.ai'  # 正式环境
        # self.base_url = 'https://test-api.tongtong.ai'  # 测试环境
        
        # API 端点
        self.endpoints = {
            'login': '/v2/login',  # 登录获取 token
            'device_info': '/v2/device/info',  # 获取设备信息
            'device_list': '/v2/device/list',  # 设备列表
            'remote_unlock': '/v2/device/unlock',  # 远程开锁
            'remote_lock': '/v2/device/lock',  # 远程锁定
            'temp_password': '/v2/device/tempPassword',  # 生成临时密码
            'authorize': '/v2/device/authorize',  # 授权用户
            'cancel_authorize': '/v2/device/cancelAuthorize',  # 取消授权
            'battery_level': '/v2/device/battery',  # 查询电量
        }
        
        # Token 缓存
        self._token = None
        self._token_expire_time = 0
    
    def _generate_signature(self, params: Dict[str, Any], timestamp: str) -> str:
        """
        生成签名
        
        Args:
            params: 请求参数
            timestamp: 时间戳
            
        Returns:
            签名结果
        """
        # 按 key 排序
        sorted_params = sorted(params.items())
        
        # 拼接字符串
        sign_string = '&'.join([f'{k}={v}' for k, v in sorted_params])
        sign_string += f'&appSecret={self.app_secret}&timestamp={timestamp}'
        
        # SHA256 加密
        signature = hashlib.sha256(sign_string.encode('utf-8')).hexdigest().upper()
        return signature
    
    def _get_token(self) -> Optional[str]:
        """
        获取访问 Token（带缓存）
        
        Returns:
            Token 字符串，失败返回 None
        """
        # 检查缓存
        current_time = time.time()
        if self._token and current_time < self._token_expire_time:
            return self._token
        
        # 请求新 Token
        try:
            timestamp = str(int(time.time()))
            params = {
                'appKey': self.app_key,
            }
            
            signature = self._generate_signature(params, timestamp)
            params['signature'] = signature
            params['timestamp'] = timestamp
            
            response = requests.post(
                f'{self.base_url}{self.endpoints["login"]}',
                json=params,
                timeout=10
            )
            
            result = response.json()
            
            if result.get('code') == 200:
                data = result.get('data', {})
                self._token = data.get('token')
                # Token 有效期通常为 2 小时，提前 5 分钟刷新
                expire_in = data.get('expireIn', 7200) - 300
                self._token_expire_time = current_time + expire_in
                
                # 写入缓存（分布式场景）
                cache.set('tongtong_token', self._token, expire_in)
                
                logger.info(f'获取通通锁 Token 成功：{self._token[:10]}...')
                return self._token
            else:
                logger.error(f'获取通通锁 Token 失败：{result}')
                return None
                
        except Exception as e:
            logger.error(f'获取通通锁 Token 异常：{e}', exc_info=True)
            return None
    
    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Optional[Dict]:
        """
        通用请求方法
        
        Args:
            method: HTTP 方法
            endpoint: API 端点路径
            data: 请求数据
            
        Returns:
            响应结果字典
        """
        try:
            token = self._get_token()
            if not token:
                logger.error('无法获取通通锁 Token')
                return None
            
            url = f'{self.base_url}{endpoint}'
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {token}',
            }
            
            if method.upper() == 'GET':
                response = requests.get(url, params=data, headers=headers, timeout=10)
            else:
                response = requests.post(url, json=data, headers=headers, timeout=10)
            
            result = response.json()
            
            if result.get('code') == 200:
                return result.get('data')
            else:
                logger.error(f'通通锁 API 请求失败：{method} {endpoint}, 结果：{result}')
                return None
                
        except Exception as e:
            logger.error(f'通通锁 API 请求异常：{method} {endpoint}, 错误：{e}', exc_info=True)
            return None
    
    def get_device_info(self, mac_address: str) -> Optional[Dict]:
        """
        获取设备信息
        
        Args:
            mac_address: 设备 MAC 地址
            
        Returns:
            设备信息字典
        """
        data = {'macAddress': mac_address}
        return self._request('POST', self.endpoints['device_info'], data)
    
    def get_device_list(self) -> Optional[List[Dict]]:
        """
        获取设备列表
        
        Returns:
            设备列表
        """
        return self._request('GET', self.endpoints['device_list'])
    
    def remote_unlock(self, mac_address: str, order_no: str = '') -> Dict:
        """
        远程开锁
        
        Args:
            mac_address: 设备 MAC 地址
            order_no: 订单号（用于记录）
            
        Returns:
            操作结果：{'success': bool, 'message': str, 'data': dict}
        """
        try:
            data = {
                'macAddress': mac_address,
                'orderNo': order_no,  # 可选，用于记录
            }
            
            result = self._request('POST', self.endpoints['remote_unlock'], data)
            
            if result:
                logger.info(f'通通锁远程开锁成功：MAC={mac_address}, 订单={order_no}')
                return {
                    'success': True,
                    'message': '开锁成功',
                    'data': result
                }
            else:
                logger.error(f'通通锁远程开锁失败：MAC={mac_address}')
                return {
                    'success': False,
                    'message': '开锁失败，请稍后重试',
                    'data': {}
                }
                
        except Exception as e:
            logger.error(f'通通锁远程开锁异常：{e}', exc_info=True)
            return {
                'success': False,
                'message': f'开锁异常：{str(e)}',
                'data': {}
            }
    
    def remote_lock(self, mac_address: str) -> Dict:
        """
        远程锁定
        
        Args:
            mac_address: 设备 MAC 地址
            
        Returns:
            操作结果
        """
        try:
            data = {'macAddress': mac_address}
            result = self._request('POST', self.endpoints['remote_lock'], data)
            
            if result:
                logger.info(f'通通锁远程锁定成功：MAC={mac_address}')
                return {
                    'success': True,
                    'message': '锁定成功',
                    'data': result
                }
            else:
                logger.error(f'通通锁远程锁定失败：MAC={mac_address}')
                return {
                    'success': False,
                    'message': '锁定失败，请稍后重试',
                    'data': {}
                }
                
        except Exception as e:
            logger.error(f'通通锁远程锁定异常：{e}', exc_info=True)
            return {
                'success': False,
                'message': f'锁定异常：{str(e)}',
                'data': {}
            }
    
    def authorize_user(self, mac_address: str, user_id: str, 
                       start_time: int, end_time: int) -> Dict:
        """
        授权用户在指定时段内开锁
        
        Args:
            mac_address: 设备 MAC 地址
            user_id: 用户 ID
            start_time: 开始时间（Unix 时间戳）
            end_time: 结束时间（Unix 时间戳）
            
        Returns:
            操作结果
        """
        try:
            data = {
                'macAddress': mac_address,
                'userId': user_id,
                'startTime': start_time,
                'endTime': end_time,
            }
            
            result = self._request('POST', self.endpoints['authorize'], data)
            
            if result:
                logger.info(f'通通锁授权成功：MAC={mac_address}, 用户={user_id}')
                return {
                    'success': True,
                    'message': '授权成功',
                    'data': result
                }
            else:
                logger.error(f'通通锁授权失败：MAC={mac_address}, 用户={user_id}')
                return {
                    'success': False,
                    'message': '授权失败',
                    'data': {}
                }
                
        except Exception as e:
            logger.error(f'通通锁授权异常：{e}', exc_info=True)
            return {
                'success': False,
                'message': f'授权异常：{str(e)}',
                'data': {}
            }
    
    def cancel_authorization(self, mac_address: str, user_id: str) -> Dict:
        """
        取消用户授权
        
        Args:
            mac_address: 设备 MAC 地址
            user_id: 用户 ID
            
        Returns:
            操作结果
        """
        try:
            data = {
                'macAddress': mac_address,
                'userId': user_id,
            }
            
            result = self._request('POST', self.endpoints['cancel_authorize'], data)
            
            if result:
                logger.info(f'通通锁取消授权成功：MAC={mac_address}, 用户={user_id}')
                return {
                    'success': True,
                    'message': '取消授权成功',
                    'data': result
                }
            else:
                logger.error(f'通通锁取消授权失败：MAC={mac_address}, 用户={user_id}')
                return {
                    'success': False,
                    'message': '取消授权失败',
                    'data': {}
                }
                
        except Exception as e:
            logger.error(f'通通锁取消授权异常：{e}', exc_info=True)
            return {
                'success': False,
                'message': f'取消授权异常：{str(e)}',
                'data': {}
            }
    
    def get_battery_level(self, mac_address: str) -> Dict:
        """
        查询设备电量
        
        Args:
            mac_address: 设备 MAC 地址
            
        Returns:
            电量信息：{'level': int, 'is_low': bool}
        """
        try:
            data = {'macAddress': mac_address}
            result = self._request('POST', self.endpoints['battery_level'], data)
            
            if result:
                level = result.get('batteryLevel', 100)
                is_low = level < 20
                logger.info(f'通通锁电量查询成功：MAC={mac_address}, 电量={level}%')
                return {
                    'success': True,
                    'level': level,
                    'is_low': is_low,
                }
            else:
                return {
                    'success': False,
                    'level': 0,
                    'is_low': False,
                }
                
        except Exception as e:
            logger.error(f'通通锁电量查询异常：{e}', exc_info=True)
            return {
                'success': False,
                'level': 0,
                'is_low': False,
            }


# 全局单例
tongtong_service = TongtongLockService()
