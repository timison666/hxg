"""
设备和营销模块 Serializers（简化版）
"""
from rest_framework import serializers
from apps.devices.models import TongtongLock, TuyaRelay, DeviceOperationLog, DeviceAlert
from apps.marketing.models import Activity, Product, StockLog, RechargeRule


# ========== 设备模块 ==========

class TongtongLockSerializer(serializers.ModelSerializer):
    """通通锁设备序列化器"""
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)
    
    class Meta:
        model = TongtongLock
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class TuyaRelaySerializer(serializers.ModelSerializer):
    """涂鸦继电器设备序列化器"""
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)
    
    class Meta:
        model = TuyaRelay
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class DeviceOperationLogSerializer(serializers.ModelSerializer):
    """设备操作日志序列化器"""
    operation_type_name = serializers.CharField(source='get_operation_type_display', read_only=True)
    operation_result_name = serializers.CharField(source='get_operation_result_display', read_only=True)
    
    class Meta:
        model = DeviceOperationLog
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class DeviceAlertSerializer(serializers.ModelSerializer):
    """设备告警序列化器"""
    alert_type_name = serializers.CharField(source='get_alert_type_display', read_only=True)
    alert_level_name = serializers.CharField(source='get_alert_level_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = DeviceAlert
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


# ========== 营销模块 ==========

class ActivitySerializer(serializers.ModelSerializer):
    """活动序列化器"""
    activity_type_name = serializers.CharField(source='get_activity_type_display', read_only=True)
    
    class Meta:
        model = Activity
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductListSerializer(serializers.ModelSerializer):
    """商品列表序列化器"""
    category_name = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'code', 'category', 'category_name',
            'price', 'stock', 'cover_image', 'is_active', 'sort_order'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductDetailSerializer(serializers.ModelSerializer):
    """商品详情序列化器"""
    category_name = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class StockLogSerializer(serializers.ModelSerializer):
    """库存变动日志序列化器"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    reason_type_name = serializers.CharField(source='get_reason_type_display', read_only=True)
    
    class Meta:
        model = StockLog
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class RechargeRuleSerializer(serializers.ModelSerializer):
    """储值满赠规则序列化器"""
    class Meta:
        model = RechargeRule
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
