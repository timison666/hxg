"""
订单模块 Serializers
"""
from rest_framework import serializers
from apps.orders.models import Order, OrderItem, PaymentRecord, RefundRecord
from common.constants import OrderStatus


class OrderItemListSerializer(serializers.ModelSerializer):
    """订单明细列表序列化器"""
    total_price_str = serializers.CharField(source='total_price', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product_id', 'product_name', 'price', 'quantity', 'total_price', 'total_price_str']
        read_only_fields = ['id', 'created_at']


class OrderListSerializer(serializers.ModelSerializer):
    """订单列表序列化器"""
    room_name = serializers.CharField(source='room_name', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_name = serializers.CharField(source='get_payment_method_display', read_only=True)
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_no', 'room_name', 'booking_date', 'start_time', 'end_time',
            'total_amount', 'paid_amount', 'status', 'status_name',
            'payment_method', 'payment_method_name', 'items_count',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_items_count(self, obj):
        return obj.items.count()


class OrderDetailSerializer(serializers.ModelSerializer):
    """订单详情序列化器"""
    items = OrderItemListSerializer(many=True, read_only=True)
    room_name = serializers.CharField(source='room_name', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_name = serializers.CharField(source='get_payment_method_display', read_only=True)
    payments = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_payments(self, obj):
        return [
            {
                'payment_no': p.payment_no,
                'amount': float(p.amount),
                'method': p.payment_method,
                'status': p.status,
                'paid_at': str(p.paid_at) if p.paid_at else None,
            }
            for p in obj.payments.all()
        ]


class PaymentRecordSerializer(serializers.ModelSerializer):
    """支付记录序列化器"""
    order_no = serializers.CharField(source='order.order_no', read_only=True)
    payment_method_name = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = PaymentRecord
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class RefundRecordSerializer(serializers.ModelSerializer):
    """退款记录序列化器"""
    order_no = serializers.CharField(source='order.order_no', read_only=True)
    refund_method_name = serializers.SerializerMethodField()
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = RefundRecord
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_refund_method_name(self, obj):
        method_mapping = {
            'original': '原路退回',
            'balance': '退回余额',
        }
        return method_mapping.get(obj.refund_method, obj.refund_method)
