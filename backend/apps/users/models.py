"""
用户模块 Models
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from common.constants import MemberLevel, Gender


class User(AbstractUser):
    """
    用户表
    继承 Django 的 AbstractUser，包含基础用户字段
    """
    # 扩展字段
    openid = models.CharField('微信 OpenID', max_length=64, unique=True, blank=True, null=True)
    unionid = models.CharField('微信 UnionID', max_length=64, blank=True, null=True)
    phone = models.CharField('手机号', max_length=11, blank=True, null=True)
    avatar = models.URLField('头像 URL', blank=True, null=True)
    nickname = models.CharField('昵称', max_length=50, blank=True, null=True)
    gender = models.CharField('性别', max_length=10, choices=Gender.CHOICES, default=Gender.UNKNOWN)
    
    # 会员相关
    member_level = models.CharField('会员等级', max_length=20, choices=MemberLevel.CHOICES, default=MemberLevel.NORMAL)
    growth_value = models.IntegerField('成长值', default=0)
    is_disabled = models.BooleanField('是否禁用', default=False)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    last_login_at = models.DateTimeField('最后登录时间', blank=True, null=True)
    
    class Meta:
        db_table = 'users_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.username or self.phone or f'User-{self.id}'


class MemberWallet(models.Model):
    """
    会员钱包表（储值、积分）
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet', verbose_name='用户')
    
    # 储值余额
    balance = models.DecimalField('储值余额', max_digits=10, decimal_places=2, default=0.00)
    total_recharge = models.DecimalField('累计充值金额', max_digits=10, decimal_places=2, default=0.00)
    total_consumption = models.DecimalField('累计消费金额', max_digits=10, decimal_places=2, default=0.00)
    
    # 积分
    points = models.IntegerField('可用积分', default=0)
    total_points = models.IntegerField('累计获得积分', default=0)
    used_points = models.IntegerField('已使用积分', default=0)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users_member_wallet'
        verbose_name = '会员钱包'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return f'{self.user.nickname} - 余额：{self.balance} - 积分：{self.points}'


class MemberLevelConfig(models.Model):
    """
    会员等级配置表
    """
    level = models.CharField('等级标识', max_length=20, choices=MemberLevel.CHOICES, unique=True)
    name = models.CharField('等级名称', max_length=50)
    min_recharge = models.DecimalField('最低充值金额', max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField('折扣率', max_digits=3, decimal_places=2, default=1.00)
    growth_multiplier = models.DecimalField('成长值倍数', max_digits=3, decimal_places=1, default=1.0)
    
    # 权益
    birthday_free = models.BooleanField('生日免单', default=False)
    free_tea = models.BooleanField('免费茶水', default=False)
    priority_booking = models.BooleanField('优先预约', default=False)
    exclusive_service = models.BooleanField('专属客服', default=False)
    
    # 描述
    description = models.TextField('权益描述', blank=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users_member_level_config'
        verbose_name = '会员等级配置'
        verbose_name_plural = verbose_name
        ordering = ['min_recharge']
    
    def __str__(self):
        return self.name


class CouponTemplate(models.Model):
    """
    优惠券模板表
    """
    name = models.CharField('优惠券名称', max_length=100)
    coupon_type = models.CharField('优惠券类型', max_length=20, 
                                   choices=[('discount', '折扣券'), ('cash', '满减券'), ('no_threshold', '无门槛券')])
    
    # 优惠内容
    discount = models.DecimalField('折扣率', max_digits=3, decimal_places=2, blank=True, null=True)  # 折扣券使用
    min_amount = models.DecimalField('最低消费金额', max_digits=10, decimal_places=2, default=0)  # 使用门槛
    max_amount = models.DecimalField('最高抵扣金额', max_digits=10, decimal_places=2, blank=True, null=True)  # 折扣券封顶
    value = models.DecimalField('面额/抵扣金额', max_digits=10, decimal_places=2)  # 满减券/无门槛券的面额
    
    # 发放规则
    total_count = models.IntegerField('发放总量', default=0)  # 0 表示不限量
    per_person_limit = models.IntegerField('每人限领', default=1)
    
    # 有效期
    valid_type = models.CharField('有效期类型', max_length=20, 
                                  choices=[('fixed', '固定日期'), ('days', '领取后 N 天有效')], default='fixed')
    valid_start = models.DateField('有效期开始', blank=True, null=True)
    valid_end = models.DateField('有效期结束', blank=True, null=True)
    valid_days = models.IntegerField('有效天数', default=0)  # 领取后 N 天有效
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users_coupon_template'
        verbose_name = '优惠券模板'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class Coupon(models.Model):
    """
    用户优惠券表
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coupons', verbose_name='用户')
    template = models.ForeignKey(CouponTemplate, on_delete=models.CASCADE, verbose_name='优惠券模板')
    
    # 优惠券信息（冗余字段，避免关联查询）
    name = models.CharField('优惠券名称', max_length=100)
    coupon_type = models.CharField('优惠券类型', max_length=20)
    value = models.DecimalField('面额', max_digits=10, decimal_places=2)
    discount = models.DecimalField('折扣率', max_digits=3, decimal_places=2, blank=True, null=True)
    min_amount = models.DecimalField('最低消费金额', max_digits=10, decimal_places=2, default=0)
    max_amount = models.DecimalField('最高抵扣金额', max_digits=10, decimal_places=2, blank=True, null=True)
    
    # 状态
    status = models.CharField('状态', max_length=20, 
                              choices=[('unused', '未使用'), ('used', '已使用'), ('expired', '已过期')],
                              default='unused')
    
    # 有效期
    valid_start = models.DateTimeField('有效期开始', auto_now_add=True)
    valid_end = models.DateTimeField('有效期结束')
    
    # 使用时间
    used_at = models.DateTimeField('使用时间', blank=True, null=True)
    used_order = models.CharField('使用订单号', max_length=64, blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users_coupon'
        verbose_name = '用户优惠券'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'valid_end']),
        ]
    
    def __str__(self):
        return f'{self.user.nickname} - {self.name}'


class MemberGrowthLog(models.Model):
    """
    会员成长值记录表
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='growth_logs', verbose_name='用户')
    
    # 成长值变化
    change_value = models.IntegerField('变化值', default=0)  # 正数增加，负数减少
    total_value = models.IntegerField('变化后总成长值')
    
    # 来源
    source = models.CharField('来源', max_length=50, 
                              choices=[
                                  ('consumption', '消费获得'),
                                  ('recharge', '充值获得'),
                                  ('activity', '活动奖励'),
                                  ('manual', '手动调整'),
                              ])
    description = models.TextField('描述', blank=True)
    
    # 关联
    order_id = models.CharField('关联订单号', max_length=64, blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'users_member_growth_log'
        verbose_name = '会员成长值记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.user.nickname} - 成长值变化：{self.change_value}'
