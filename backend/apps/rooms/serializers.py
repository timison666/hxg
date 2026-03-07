"""
包间模块 Serializers
"""
from rest_framework import serializers
from apps.rooms.models import Room, RoomType, RoomPriceRule, RoomBooking


class RoomTypeSerializer(serializers.ModelSerializer):
    """包间类型序列化器"""
    class Meta:
        model = RoomType
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomListSerializer(serializers.ModelSerializer):
    """包间列表序列化器"""
    room_type_name = serializers.CharField(source='room_type.name', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Room
        fields = [
            'id', 'name', 'code', 'room_type', 'room_type_name',
            'hourly_price', 'member_price', 'status', 'status_name',
            'cover_image', 'sort_order', 'is_active'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomDetailSerializer(serializers.ModelSerializer):
    """包间详情序列化器"""
    room_type = RoomTypeSerializer(read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Room
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomPriceRuleSerializer(serializers.ModelSerializer):
    """包间价格规则序列化器"""
    room_name = serializers.CharField(source='room.name', read_only=True)
    rule_type_name = serializers.CharField(source='get_rule_type_display', read_only=True)
    
    class Meta:
        model = RoomPriceRule
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomBookingSerializer(serializers.ModelSerializer):
    """包间预约记录序列化器"""
    room_name = serializers.CharField(source='room.name', read_only=True)
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = RoomBooking
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
