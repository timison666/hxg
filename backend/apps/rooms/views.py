"""
包间管理模块 Views
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, time, timedelta

from apps.rooms.models import Room, RoomType, RoomPriceRule, RoomBooking, RoomStatusLog
from apps.rooms.serializers import (
    RoomTypeSerializer, RoomListSerializer, RoomDetailSerializer,
    RoomPriceRuleSerializer, RoomBookingSerializer
)
from common.utils import response_success, response_error
from common.constants import RoomStatus


class RoomTypeViewSet(viewsets.ModelViewSet):
    """
    包间类型管理
    
    list: 获取类型列表
    retrieve: 获取类型详情
    create: 新增类型
    update: 更新类型
    destroy: 删除类型
    """
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['is_active']
    ordering_fields = ['sort_order', 'created_at']
    
    def get_queryset(self):
        return RoomType.objects.all().order_by('sort_order')


class RoomViewSet(viewsets.ModelViewSet):
    """
    包间管理
    
    list: 获取包间列表
    retrieve: 获取包间详情
    create: 新增包间
    update: 更新包间
    destroy: 删除包间
    update_status: 更新包间状态
    batch_update_price: 批量修改价格
    available_rooms: 查询可用包间
    """
    queryset = Room.objects.all()
    serializer_class = RoomDetailSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['room_type', 'status', 'is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['sort_order', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return RoomListSerializer
        return RoomDetailSerializer
    
    def get_queryset(self):
        return Room.objects.select_related('room_type').all()
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def available_rooms(self, request):
        """
        查询指定时段可用的包间
        
        query params:
        - date: 日期 (YYYY-MM-DD)
        - start_time: 开始时间 (HH:MM)
        - end_time: 结束时间 (HH:MM)
        - room_type: 包间类型 ID（可选）
        """
        try:
            date_str = request.query_params.get('date')
            start_time_str = request.query_params.get('start_time')
            end_time_str = request.query_params.get('end_time')
            room_type_id = request.query_params.get('room_type')
            
            if not all([date_str, start_time_str, end_time_str]):
                return Response(response_error('请提供完整的日期和时间信息'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # 解析日期时间
            booking_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            start_time = datetime.strptime(start_time_str, '%H:%M').time()
            end_time = datetime.strptime(end_time_str, '%H:%M').time()
            
            # 基础查询
            rooms = Room.objects.filter(
                is_active=True,
                status=RoomStatus.AVAILABLE
            )
            
            if room_type_id:
                rooms = rooms.filter(room_type_id=room_type_id)
            
            # 排除已预约的包间
            booked_room_ids = RoomBooking.objects.filter(
                booking_date=booking_date,
                status__in=['pending', 'confirmed']
            ).filter(
                Q(start_time__lt=end_time, end_time__gt=start_time)
            ).values_list('room_id', flat=True)
            
            rooms = rooms.exclude(id__in=booked_room_ids)
            
            # 序列化返回
            serializer = RoomListSerializer(rooms, many=True)
            return Response(response_success({
                'rooms': serializer.data,
                'count': rooms.count()
            }))
            
        except Exception as e:
            return Response(response_error(f'查询失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """
        更新包间状态
        
        request body:
        {
            "status": "available|booked|occupied|maintenance",
            "reason": "变更原因"
        }
        """
        try:
            room = self.get_object()
            new_status = request.data.get('status')
            reason = request.data.get('reason', '')
            
            if not new_status:
                return Response(response_error('请提供新状态'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            old_status = room.status
            room.status = new_status
            room.save()
            
            # 记录状态变更日志
            RoomStatusLog.objects.create(
                room=room,
                old_status=old_status,
                new_status=new_status,
                reason=reason,
                operator_id=request.user.id
            )
            
            return Response(response_success({
                'message': '状态更新成功',
                'old_status': old_status,
                'new_status': new_status
            }))
            
        except Exception as e:
            return Response(response_error(f'更新失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def batch_update_price(self, request):
        """
        批量修改包间价格
        
        request body:
        {
            "room_ids": [1, 2, 3],
            "hourly_price": 50.00,
            "member_price": 40.00
        }
        """
        try:
            room_ids = request.data.get('room_ids', [])
            hourly_price = request.data.get('hourly_price')
            member_price = request.data.get('member_price')
            
            if not room_ids:
                return Response(response_error('请指定包间'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            count = 0
            for room in Room.objects.filter(id__in=room_ids):
                if hourly_price is not None:
                    room.hourly_price = hourly_price
                if member_price is not None:
                    room.member_price = member_price
                room.save()
                count += 1
            
            return Response(response_success({
                'message': f'成功更新{count}个包间价格'
            }))
            
        except Exception as e:
            return Response(response_error(f'更新失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class RoomPriceRuleViewSet(viewsets.ModelViewSet):
    """
    包间价格规则管理
    
    list: 获取价格规则列表
    retrieve: 获取价格规则详情
    create: 新增价格规则
    update: 更新价格规则
    destroy: 删除价格规则
    """
    queryset = RoomPriceRule.objects.all()
    serializer_class = RoomPriceRuleSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['room', 'rule_type', 'is_active']
    ordering_fields = ['start_time', 'created_at']
    
    def get_queryset(self):
        return RoomPriceRule.objects.select_related('room').all()


class RoomBookingViewSet(viewsets.ModelViewSet):
    """
    包间预约记录管理
    
    list: 获取预约记录列表
    retrieve: 获取预约记录详情
    create: 创建预约记录
    cancel: 取消预约
    """
    queryset = RoomBooking.objects.all()
    serializer_class = RoomBookingSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['room', 'user', 'status', 'booking_date']
    ordering_fields = ['booking_date', 'start_time', 'created_at']
    
    def get_queryset(self):
        return RoomBooking.objects.select_related('room', 'user').all()
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        取消预约
        
        request body:
        {
            "reason": "取消原因"
        }
        """
        try:
            booking = self.get_object()
            reason = request.data.get('reason', '')
            
            if booking.status == 'cancelled':
                return Response(response_error('该预约已取消'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            booking.status = 'cancelled'
            booking.save()
            
            # 释放包间
            if booking.room:
                booking.room.status = RoomStatus.AVAILABLE
                booking.room.save()
            
            # TODO: 如果已支付，触发退款流程
            
            return Response(response_success({'message': '取消成功'}))
            
        except Exception as e:
            return Response(response_error(f'取消失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
