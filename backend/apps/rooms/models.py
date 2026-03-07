"""
包间模块 Models
"""
from django.db import models
from common.constants import RoomStatus


class RoomType(models.Model):
    """
    包间类型表
    """
    name = models.CharField('类型名称', max_length=50)  # 如：4 人房、6 人房、VIP 包间
    code = models.CharField('类型编码', max_length=20, unique=True)  # 如：room_4, room_6
    
    # 容纳人数
    min_people = models.IntegerField('最少人数', default=2)
    max_people = models.IntegerField('最多人数', default=6)
    
    # 配置描述
    facilities = models.TextField('设施配置', blank=True)  # 如：空调、独立卫生间、茶水台
    description = models.TextField('类型描述', blank=True)
    
    # 排序
    sort_order = models.IntegerField('排序', default=0)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'rooms_room_type'
        verbose_name = '包间类型'
        verbose_name_plural = verbose_name
        ordering = ['sort_order']
    
    def __str__(self):
        return self.name


class Room(models.Model):
    """
    包间表
    """
    # 基础信息
    name = models.CharField('包间名称', max_length=100)  # 如：A01 包间
    code = models.CharField('包间编号', max_length=20, unique=True)  # 内部编号
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name='rooms', verbose_name='包间类型')
    
    # 价格
    hourly_price = models.DecimalField('小时价格', max_digits=8, decimal_places=2)
    member_price = models.DecimalField('会员价格', max_digits=8, decimal_places=2, blank=True, null=True)
    
    # 状态
    status = models.CharField('当前状态', max_length=20, choices=RoomStatus.CHOICES, default=RoomStatus.AVAILABLE)
    
    # 设施配置
    facilities = models.TextField('设施配置', blank=True)
    description = models.TextField('包间描述', blank=True)
    
    # 图片
    cover_image = models.URLField('封面图片 URL', blank=True, null=True)
    images = models.JSONField('图片列表', default=list, blank=True)
    
    # 关联设备
    tongtong_lock = models.ForeignKey(
        'devices.TongtongLock', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='rooms',
        verbose_name='关联通通锁'
    )
    tuya_relay = models.ForeignKey(
        'devices.TuyaRelay', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='rooms',
        verbose_name='关联涂鸦继电器'
    )
    
    # 排序
    sort_order = models.IntegerField('排序', default=0)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'rooms_room'
        verbose_name = '包间'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'id']
    
    def __str__(self):
        return self.name


class RoomPriceRule(models.Model):
    """
    包间价格规则表（分时段定价）
    """
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='price_rules', verbose_name='包间')
    
    # 规则类型
    rule_type = models.CharField('规则类型', max_length=20,
                                 choices=[
                                     ('weekday', '工作日'),
                                     ('weekend', '周末'),
                                     ('holiday', '节假日'),
                                     ('special', '特殊时段'),
                                 ])
    
    # 时段
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    
    # 价格
    price = models.DecimalField('价格', max_digits=8, decimal_places=2)
    
    # 有效期
    valid_start = models.DateField('有效期开始', blank=True, null=True)
    valid_end = models.DateField('有效期结束', blank=True, null=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'rooms_room_price_rule'
        verbose_name = '包间价格规则'
        verbose_name_plural = verbose_name
        ordering = ['room', 'start_time']
    
    def __str__(self):
        return f'{self.room.name} - {self.get_rule_type_display()} {self.start_time}-{self.end_time}'


class RoomBooking(models.Model):
    """
    包间预约记录表（临时锁定）
    """
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings', verbose_name='包间')
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='用户')
    order = models.OneToOneField('orders.Order', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='关联订单')
    
    # 预约时段
    booking_date = models.DateField('预约日期')
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    
    # 状态
    status = models.CharField('状态', max_length=20,
                              choices=[
                                  ('pending', '待支付'),
                                  ('confirmed', '已确认'),
                                  ('cancelled', '已取消'),
                                  ('expired', '已过期'),
                              ],
                              default='pending')
    
    # 锁定到期时间
    lock_expired_at = models.DateTimeField('锁定到期时间')
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'rooms_room_booking'
        verbose_name = '包间预约记录'
        verbose_name_plural = verbose_name
        ordering = ['-booking_date', '-start_time']
        indexes = [
            models.Index(fields=['room', 'booking_date']),
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f'{self.room.name} - {self.booking_date} {self.start_time}'


class RoomStatusLog(models.Model):
    """
    包间状态变更日志表
    """
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='status_logs', verbose_name='包间')
    
    # 状态变化
    old_status = models.CharField('原状态', max_length=20, choices=RoomStatus.CHOICES)
    new_status = models.CharField('新状态', max_length=20, choices=RoomStatus.CHOICES)
    
    # 变更原因
    reason = models.CharField('变更原因', max_length=100,
                              choices=[
                                  ('booking', '预约'),
                                  ('check_in', '入住'),
                                  ('check_out', '离店'),
                                  ('maintenance', '维护'),
                                  ('manual', '手动调整'),
                              ])
    description = models.TextField('描述', blank=True)
    
    # 关联
    order_id = models.CharField('关联订单号', max_length=64, blank=True, null=True)
    operator_id = models.IntegerField('操作人 ID', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'rooms_room_status_log'
        verbose_name = '包间状态变更日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.room.name} - {self.old_status} -> {self.new_status}'
