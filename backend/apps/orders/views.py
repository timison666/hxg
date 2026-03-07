"""
订单管理模块 Views
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Count, F
from django.utils import timezone
from datetime import datetime, timedelta

from apps.orders.models import Order, OrderItem, PaymentRecord, RefundRecord
from apps.orders.serializers import (
    OrderListSerializer, OrderDetailSerializer,
    PaymentRecordSerializer, RefundRecordSerializer
)
from common.utils import response_success, response_error, generate_order_no
from common.constants import OrderStatus, PaymentMethod


class OrderViewSet(viewsets.ModelViewSet):
    """
    订单管理
    
    list: 获取订单列表
    retrieve: 获取订单详情
    create: 创建订单
    cancel: 取消订单
    refund: 退款处理
    statistics: 订单统计
    """
    queryset = Order.objects.all()
    serializer_class = OrderDetailSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_method', 'booking_date']
    search_fields = ['order_no', 'user__phone', 'room__name']
    ordering_fields = ['created_at', 'total_amount']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        return OrderDetailSerializer
    
    def get_queryset(self):
        return Order.objects.select_related('user', 'room').prefetch_related('items').all()
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        取消订单
        
        request body:
        {
            "reason": "取消原因",
            "refund_type": "full|half|none"
        }
        """
        try:
            order = self.get_object()
            reason = request.data.get('reason', '')
            refund_type = request.data.get('refund_type', 'full')
            
            if order.status in [OrderStatus.CANCELLED, OrderStatus.COMPLETED]:
                return Response(response_error('该订单不可取消'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # 更新订单状态
            order.status = OrderStatus.CANCELLED
            order.refund_reason = reason
            order.save()
            
            # 释放包间
            if order.room:
                from common.constants import RoomStatus
                order.room.status = RoomStatus.AVAILABLE
                order.room.save()
            
            # 触发退款
            if order.paid_amount > 0 and refund_type != 'none':
                refund_amount = order.paid_amount
                if refund_type == 'half':
                    refund_amount = refund_amount / 2
                
                # 创建退款记录
                RefundRecord.objects.create(
                    order=order,
                    payment=order.payments.first(),
                    refund_no=generate_order_no().replace('ORD', 'REF'),
                    refund_amount=refund_amount,
                    refund_reason=reason,
                    refund_method='original',
                    status='pending'
                )
            
            return Response(response_success({'message': '取消成功'}))
            
        except Exception as e:
            return Response(response_error(f'取消失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def refund(self, request, pk=None):
        """
        退款处理
        
        request body:
        {
            "amount": 100.00,
            "reason": "退款原因",
            "action": "approve|reject",
            "remark": "审核意见"
        }
        """
        try:
            order = self.get_object()
            amount = request.data.get('amount')
            reason = request.data.get('reason', '')
            action = request.data.get('action')
            remark = request.data.get('remark', '')
            
            if not order.refunds.exists():
                return Response(response_error('该订单没有退款申请'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            refund = order.refunds.first()
            
            if action == 'approve':
                refund.status = 'approved'
                refund.audit_remark = remark
                refund.audited_at = timezone.now()
                refund.handler_id = request.user.id
                refund.save()
                
                # TODO: 调用支付平台退款接口
                
                return Response(response_success({'message': '退款审核通过'}))
            elif action == 'reject':
                refund.status = 'rejected'
                refund.audit_remark = remark
                refund.audited_at = timezone.now()
                refund.handler_id = request.user.id
                refund.save()
                
                return Response(response_success({'message': '退款已拒绝'}))
            else:
                return Response(response_error('请指定操作：approve 或 reject'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'处理失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        订单统计
        
        query params:
        - start_date: 开始日期
        - end_date: 结束日期
        """
        try:
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')
            
            if not all([start_date_str, end_date_str]):
                # 默认统计今天
                today = timezone.now().date()
                start_date = datetime.combine(today, datetime.min.time())
                end_date = datetime.combine(today, datetime.max.time())
            else:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d') + timedelta(days=1)
            
            # 基础查询
            orders = Order.objects.filter(
                created_at__range=[start_date, end_date]
            )
            
            # 统计数据
            stats = {
                'total_orders': orders.count(),
                'total_revenue': orders.filter(
                    status__in=[OrderStatus.COMPLETED, OrderStatus.IN_USE]
                ).aggregate(total=Sum('paid_amount'))['total'] or 0,
                'pending_payment': orders.filter(status=OrderStatus.PENDING_PAYMENT).count(),
                'in_use': orders.filter(status=OrderStatus.IN_USE).count(),
                'completed': orders.filter(status=OrderStatus.COMPLETED).count(),
                'cancelled': orders.filter(status=OrderStatus.CANCELLED).count(),
                'refunding': orders.filter(status=OrderStatus.REFUNDING).count(),
            }
            
            # 按支付方式统计
            payment_stats = orders.filter(
                status__in=[OrderStatus.COMPLETED, OrderStatus.IN_USE]
            ).values('payment_method').annotate(
                count=Count('id'),
                total=Sum('paid_amount')
            )
            
            stats['by_payment_method'] = list(payment_stats)
            
            # 按包间类型统计
            room_stats = orders.filter(
                status__in=[OrderStatus.COMPLETED, OrderStatus.IN_USE]
            ).values('room__room_type__name').annotate(
                count=Count('id'),
                total=Sum('total_amount')
            )
            
            stats['by_room_type'] = list(room_stats)
            
            return Response(response_success(stats))
            
        except Exception as e:
            return Response(response_error(f'统计失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PaymentRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """
    支付记录查看
    
    list: 获取支付记录列表
    retrieve: 获取支付记录详情
    """
    queryset = PaymentRecord.objects.all()
    serializer_class = PaymentRecordSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_method', 'order']
    ordering_fields = ['created_at', 'amount']
    
    def get_queryset(self):
        return PaymentRecord.objects.select_related('order').all()


class RefundRecordViewSet(viewsets.ModelViewSet):
    """
    退款记录管理
    
    list: 获取退款记录列表
    retrieve: 获取退款记录详情
    audit: 审核退款
    """
    queryset = RefundRecord.objects.all()
    serializer_class = RefundRecordSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'order']
    ordering_fields = ['created_at', 'refund_amount']
    
    def get_queryset(self):
        return RefundRecord.objects.select_related('order', 'payment').all()
    
    @action(detail=True, methods=['post'])
    def audit(self, request, pk=None):
        """
        审核退款
        
        request body:
        {
            "action": "approve|reject",
            "remark": "审核意见"
        }
        """
        try:
            refund = self.get_object()
            action = request.data.get('action')
            remark = request.data.get('remark', '')
            
            if action == 'approve':
                refund.status = 'approved'
                refund.audit_remark = remark
                refund.audited_at = timezone.now()
                refund.handler_id = request.user.id
                refund.save()
                
                # TODO: 执行退款操作
                
                return Response(response_success({'message': '审核通过'}))
            elif action == 'reject':
                refund.status = 'rejected'
                refund.audit_remark = remark
                refund.audited_at = timezone.now()
                refund.handler_id = request.user.id
                refund.save()
                
                return Response(response_success({'message': '已拒绝退款'}))
            else:
                return Response(response_error('请指定操作'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response(response_error(f'审核失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
