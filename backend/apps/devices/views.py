"""
设备管理模块 Views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.devices.models import TongtongLock, TuyaRelay, DeviceOperationLog, DeviceAlert
from apps.devices.serializers import (
    TongtongLockSerializer, TuyaRelaySerializer, 
    DeviceOperationLogSerializer, DeviceAlertSerializer
)
from apps.devices.tongtong_service import tongtong_service
from apps.devices.tuya_service import tuya_service
from common.utils import response_success, response_error
from common.constants import DeviceStatus


class TongtongLockViewSet(viewsets.ModelViewSet):
    """
    通通锁设备管理
    
    list: 获取设备列表
    retrieve: 获取设备详情
    create: 添加设备
    update: 更新设备
    destroy: 删除设备
    bind_room: 绑定包间
    unlock: 远程开锁
    lock: 远程锁定
    check_battery: 查询电量
    """
    queryset = TongtongLock.objects.all()
    serializer_class = TongtongLockSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'is_active', 'room']
    search_fields = ['device_name', 'mac_address']
    ordering_fields = ['created_at', 'battery_level']
    
    def get_queryset(self):
        """获取当前用户的设备列表（管理员可看所有）"""
        user = self.request.user
        if user.is_staff:
            return TongtongLock.objects.all()
        return TongtongLock.objects.filter(is_active=True)
    
    @action(detail=True, methods=['post'])
    def bind_room(self, request, pk=None):
        """
        绑定包间
        
        request body:
        {
            "room_id": 1
        }
        """
        try:
            lock = self.get_object()
            room_id = request.data.get('room_id')
            
            if not room_id:
                return Response(response_error('请指定包间 ID'))
            
            from apps.rooms.models import Room
            room = Room.objects.get(id=room_id)
            
            # 检查设备是否已被其他包间绑定
            if lock.room and lock.room != room:
                return Response(response_error('该设备已被其他包间绑定'))
            
            # 绑定关系
            lock.room = room
            lock.save()
            
            # 记录日志
            DeviceOperationLog.objects.create(
                device_type='tongtong_lock',
                device_id=lock.id,
                device_name=lock.device_name,
                operation_type='bind_room',
                operation_result='success',
                description=f'绑定包间：{room.name}',
                room_id=room.id,
                operator_id=request.user.id,
                operator_type='admin',
            )
            
            return Response(response_success({
                'message': '绑定成功',
                'room_name': room.name
            }))
            
        except Exception as e:
            return Response(response_error(f'绑定失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def unlock(self, request, pk=None):
        """
        远程开锁
        
        request body:
        {
            "order_no": "ORD202603070001"  # 可选，订单号
        }
        """
        try:
            lock = self.get_object()
            order_no = request.data.get('order_no', '')
            
            # 调用 SDK
            result = tongtong_service.remote_unlock(lock.mac_address, order_no)
            
            # 记录操作日志
            DeviceOperationLog.objects.create(
                device_type='tongtong_lock',
                device_id=lock.id,
                device_name=lock.device_name,
                operation_type='unlock',
                operation_result='success' if result['success'] else 'failed',
                description=result['message'],
                request_data={'order_no': order_no},
                response_data=result,
                room_id=lock.room.id if lock.room else None,
                operator_id=request.user.id,
                operator_type='admin',
            )
            
            if result['success']:
                # 更新设备状态
                lock.last_operation_at = __import__('django.utils.timezone').utils.timezone.now()
                lock.save()
                
                return Response(response_success(result))
            else:
                return Response(response_error(result['message']), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'开锁失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def lock(self, request, pk=None):
        """
        远程锁定
        """
        try:
            lock = self.get_object()
            
            # 调用 SDK
            result = tongtong_service.remote_lock(lock.mac_address)
            
            # 记录操作日志
            DeviceOperationLog.objects.create(
                device_type='tongtong_lock',
                device_id=lock.id,
                device_name=lock.device_name,
                operation_type='lock',
                operation_result='success' if result['success'] else 'failed',
                description=result['message'],
                response_data=result,
                room_id=lock.room.id if lock.room else None,
                operator_id=request.user.id,
                operator_type='admin',
            )
            
            if result['success']:
                lock.last_operation_at = __import__('django.utils.timezone').utils.timezone.now()
                lock.save()
                return Response(response_success(result))
            else:
                return Response(response_error(result['message']), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'锁定失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def check_battery(self, request, pk=None):
        """
        查询电量
        """
        try:
            lock = self.get_object()
            
            # 调用 SDK
            result = tongtong_service.get_battery_level(lock.mac_address)
            
            if result['success']:
                # 更新设备电量
                lock.battery_level = result['level']
                lock.is_low_battery = result['is_low']
                lock.save()
                
                # 如果电量低，创建告警
                if result['is_low']:
                    DeviceAlert.objects.create(
                        device_type='tongtong_lock',
                        device_id=lock.id,
                        device_name=lock.device_name,
                        alert_type='low_battery',
                        alert_level='warning',
                        title='设备低电量告警',
                        message=f'{lock.device_name} 电量低于 20%，请及时更换电池',
                        room_id=lock.room.id if lock.room else None,
                    )
                
                return Response(response_success(result))
            else:
                return Response(response_error('查询失败'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'查询失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TuyaRelayViewSet(viewsets.ModelViewSet):
    """
    涂鸦继电器设备管理
    
    list: 获取设备列表
    retrieve: 获取设备详情
    create: 添加设备
    update: 更新设备
    destroy: 删除设备
    bind_room: 绑定包间
    control: 控制设备
    turn_on: 开启设备
    turn_off: 关闭设备
    get_status: 获取状态
    """
    queryset = TuyaRelay.objects.all()
    serializer_class = TuyaRelaySerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'is_active', 'room']
    search_fields = ['device_name', 'device_id']
    ordering_fields = ['created_at']
    
    @action(detail=True, methods=['post'])
    def bind_room(self, request, pk=None):
        """
        绑定包间
        
        request body:
        {
            "room_id": 1
        }
        """
        try:
            relay = self.get_object()
            room_id = request.data.get('room_id')
            
            if not room_id:
                return Response(response_error('请指定包间 ID'))
            
            from apps.rooms.models import Room
            room = Room.objects.get(id=room_id)
            
            if relay.room and relay.room != room:
                return Response(response_error('该设备已被其他包间绑定'))
            
            relay.room = room
            relay.save()
            
            # 记录日志
            DeviceOperationLog.objects.create(
                device_type='tuya_relay',
                device_id=relay.id,
                device_name=relay.device_name,
                operation_type='bind_room',
                operation_result='success',
                description=f'绑定包间：{room.name}',
                room_id=room.id,
                operator_id=request.user.id,
                operator_type='admin',
            )
            
            return Response(response_success({
                'message': '绑定成功',
                'room_name': room.name
            }))
            
        except Exception as e:
            return Response(response_error(f'绑定失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def control(self, request, pk=None):
        """
        控制设备
        
        request body:
        {
            "channel": 1,  # 通道号 1-4
            "action": "on"  # "on" 或 "off"
        }
        """
        try:
            relay = self.get_object()
            channel = request.data.get('channel', 1)
            action = request.data.get('action', 'on')
            
            # 调用 SDK
            if action == 'on':
                result = tuya_service.turn_on_device(relay.device_id, channel)
                operation_type = 'turn_on'
            else:
                result = tuya_service.turn_off_device(relay.device_id, channel)
                operation_type = 'turn_off'
            
            # 记录日志
            DeviceOperationLog.objects.create(
                device_type='tuya_relay',
                device_id=relay.id,
                device_name=relay.device_name,
                operation_type=operation_type,
                operation_result='success' if result['success'] else 'failed',
                description=result['message'],
                request_data={'channel': channel, 'action': action},
                response_data=result,
                room_id=relay.room.id if relay.room else None,
                operator_id=request.user.id,
                operator_type='admin',
            )
            
            if result['success']:
                relay.last_operation_at = __import__('django.utils.timezone').utils.timezone.now()
                relay.save()
                return Response(response_success(result))
            else:
                return Response(response_error(result['message']), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'控制失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def get_status(self, request, pk=None):
        """
        获取设备状态
        """
        try:
            relay = self.get_object()
            
            # 调用 SDK
            status_data = tuya_service.get_device_status(relay.device_id)
            
            if status_data:
                return Response(response_success(status_data))
            else:
                return Response(response_error('获取状态失败'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'获取状态失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeviceOperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    设备操作日志查看
    
    list: 获取日志列表
    retrieve: 获取日志详情
    """
    queryset = DeviceOperationLog.objects.all()
    serializer_class = DeviceOperationLogSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['device_type', 'operation_type', 'operation_result', 'room_id']
    search_fields = ['device_name', 'order_id']
    ordering_fields = ['created_at']


class DeviceAlertViewSet(viewsets.ModelViewSet):
    """
    设备告警管理
    
    list: 获取告警列表
    retrieve: 获取告警详情
    handle: 处理告警
    """
    queryset = DeviceAlert.objects.all()
    serializer_class = DeviceAlertSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['device_type', 'alert_type', 'alert_level', 'status']
    search_fields = ['title', 'message']
    ordering_fields = ['created_at']
    
    @action(detail=True, methods=['post'])
    def handle(self, request, pk=None):
        """
        处理告警
        
        request body:
        {
            "remark": "已更换电池",
            "status": "resolved"  # resolved/ignored
        }
        """
        try:
            alert = self.get_object()
            remark = request.data.get('remark', '')
            alert_status = request.data.get('status', 'resolved')
            
            alert.handle_remark = remark
            alert.status = alert_status
            alert.handler_id = request.user.id
            alert.handled_at = __import__('django.utils.timezone').utils.timezone.now()
            alert.save()
            
            return Response(response_success({'message': '处理成功'}))
            
        except Exception as e:
            return Response(response_error(f'处理失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
