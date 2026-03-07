"""
用户模块 Serializers
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.users.models import MemberWallet, Coupon, MemberLevelConfig

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    用户基础信息序列化器
    """
    member_level_name = serializers.CharField(source='get_member_level_display', read_only=True)
    gender_name = serializers.CharField(source='get_gender_display', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'nickname', 'avatar', 'phone', 'gender', 'gender_name',
            'member_level', 'member_level_name', 'growth_value',
            'created_at', 'last_login_at'
        ]
        read_only_fields = ['id', 'created_at', 'last_login_at']


class UserDetailSerializer(serializers.ModelSerializer):
    """
    用户详细信息序列化器（包含钱包、优惠券等）
    """
    wallet = serializers.SerializerMethodField()
    coupon_count = serializers.SerializerMethodField()
    member_level_name = serializers.CharField(source='get_member_level_display', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'nickname', 'avatar', 'phone', 'gender', 'gender_name',
            'member_level', 'member_level_name', 'growth_value', 'is_disabled',
            'wallet', 'coupon_count',
            'created_at', 'updated_at', 'last_login_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_login_at']
    
    def get_wallet(self, obj):
        try:
            wallet = obj.wallet
            return {
                'balance': float(wallet.balance),
                'total_recharge': float(wallet.total_recharge),
                'total_consumption': float(wallet.total_consumption),
                'points': wallet.points,
                'total_points': wallet.total_points,
                'used_points': wallet.used_points,
            }
        except MemberWallet.DoesNotExist:
            return {
                'balance': 0.00,
                'total_recharge': 0.00,
                'total_consumption': 0.00,
                'points': 0,
                'total_points': 0,
                'used_points': 0,
            }
    
    def get_coupon_count(self, obj):
        return obj.coupons.filter(status='unused').count()


class MemberWalletSerializer(serializers.ModelSerializer):
    """
    会员钱包序列化器
    """
    class Meta:
        model = MemberWallet
        fields = [
            'id', 'balance', 'total_recharge', 'total_consumption',
            'points', 'total_points', 'used_points',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CouponTemplateSerializer(serializers.ModelSerializer):
    """
    优惠券模板序列化器
    """
    valid_type_name = serializers.CharField(source='get_valid_type_display', read_only=True)
    
    class Meta:
        model = CouponTemplate
        fields = [
            'id', 'name', 'coupon_type', 'value', 'discount', 'min_amount', 'max_amount',
            'total_count', 'per_person_limit',
            'valid_type', 'valid_type_name', 'valid_start', 'valid_end', 'valid_days',
            'description', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class CouponSerializer(serializers.ModelSerializer):
    """
    用户优惠券序列化器
    """
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    coupon_type_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Coupon
        fields = [
            'id', 'template_id', 'name', 'coupon_type', 'coupon_type_name',
            'value', 'discount', 'min_amount', 'max_amount',
            'status', 'status_name',
            'valid_start', 'valid_end', 'used_at', 'used_order',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_coupon_type_name(self, obj):
        type_mapping = {
            'discount': '折扣券',
            'cash': '满减券',
            'no_threshold': '无门槛券',
        }
        return type_mapping.get(obj.coupon_type, obj.coupon_type)


class MemberLevelConfigSerializer(serializers.ModelSerializer):
    """
    会员等级配置序列化器
    """
    class Meta:
        model = MemberLevelConfig
        fields = [
            'id', 'level', 'name', 'min_recharge', 'discount', 'growth_multiplier',
            'birthday_free', 'free_tea', 'priority_booking', 'exclusive_service',
            'description', 'is_active'
        ]
        read_only_fields = ['id']
