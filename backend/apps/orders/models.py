"""
订单模块 Models
"""
from django.db import models
from common.constants import OrderStatus, PaymentMethod


class Order(models.Model):
    """
    订单主表
    """
    # 订单号
    order_no = models.CharField('订单号', max_length=64, unique=True)
    
    # 用户信息
    user = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='orders', verbose_name='用户')
    
    # 包间信息
    room = models.ForeignKey('rooms.Room', on_delete=models.PROTECT, related_name='orders', verbose_name='包间')
    room_name = models.CharField('包间名称', max_length=100)  # 冗余字段
    
    # 预约时段
    booking_date = models.DateField('预约日期')
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    duration_hours = models.DecimalField('时长（小时）', max_digits=5, decimal_places=2)
    
    # 价格信息
    original_price = models.DecimalField('原价', max_digits=10, decimal_places=2)
    member_discount = models.DecimalField('会员折扣', max_digits=3, decimal_places=2, default=1.00)
    discount_price = models.DecimalField('折扣后价格', max_digits=10, decimal_places=2)
    
    # 优惠券抵扣
    coupon_id = models.IntegerField('优惠券 ID', blank=True, null=True)
    coupon_amount = models.DecimalField('优惠券抵扣金额', max_digits=10, decimal_places=2, default=0)
    
    # 积分抵扣
    points_used = models.IntegerField('使用积分', default=0)
    points_amount = models.DecimalField('积分抵扣金额', max_digits=10, decimal_places=2, default=0)
    
    # 储值支付
    balance_paid = models.DecimalField('储值支付金额', max_digits=10, decimal_places=2, default=0)
    
    # 第三方支付
    third_party_paid = models.DecimalField('第三方支付金额', max_digits=10, decimal_places=2, default=0)
    
    # 订单总价
    total_amount = models.DecimalField('订单总金额', max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField('已支付金额', max_digits=10, decimal_places=2, default=0)
    
    # 状态
    status = models.CharField('订单状态', max_length=30, choices=OrderStatus.CHOICES, default=OrderStatus.PENDING_PAYMENT)
    
    # 支付方式
    payment_method = models.CharField('支付方式', max_length=20, choices=PaymentMethod.CHOICES, blank=True, null=True)
    
    # 设备控制
    is_unlocked = models.BooleanField('是否已开锁', default=False)
    unlocked_at = models.DateTimeField('开锁时间', blank=True, null=True)
    is_devices_on = models.BooleanField('设备是否开启', default=False)
    
    # 结算信息
    actual_end_time = models.DateTimeField('实际结束时间', blank=True, null=True)
    extra_hours = models.DecimalField('额外时长（小时）', max_digits=5, decimal_places=2, default=0)
    extra_amount = models.DecimalField('额外费用', max_digits=10, decimal_places=2, default=0)
    settled_at = models.DateTimeField('结算时间', blank=True, null=True)
    
    # 退款信息
    refund_reason = models.TextField('退款原因', blank=True)
    refunded_at = models.DateTimeField('退款时间', blank=True, null=True)
    
    # 备注
    remark = models.TextField('备注', blank=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    paid_at = models.DateTimeField('支付时间', blank=True, null=True)
    
    class Meta:
        db_table = 'orders_order'
        verbose_name = '订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['room', 'booking_date']),
            models.Index(fields=['order_no']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return self.order_no


class OrderItem(models.Model):
    """
    订单明细表（加购商品）
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='订单')
    
    # 商品信息
    product_id = models.IntegerField('商品 ID')
    product_name = models.CharField('商品名称', max_length=100)
    product_image = models.URLField('商品图片 URL', blank=True, null=True)
    
    # 价格
    price = models.DecimalField('单价', max_digits=8, decimal_places=2)
    quantity = models.IntegerField('数量', default=1)
    total_price = models.DecimalField('总价', max_digits=10, decimal_places=2)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'orders_order_item'
        verbose_name = '订单明细'
        verbose_name_plural = verbose_name
        ordering = ['id']
    
    def __str__(self):
        return f'{self.product_name} x {self.quantity}'


class PaymentRecord(models.Model):
    """
    支付记录表
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments', verbose_name='订单')
    
    # 支付信息
    payment_no = models.CharField('支付流水号', max_length=64, unique=True)
    payment_method = models.CharField('支付方式', max_length=20, choices=PaymentMethod.CHOICES)
    
    # 金额
    amount = models.DecimalField('支付金额', max_digits=10, decimal_places=2)
    
    # 第三方支付信息
    third_party_type = models.CharField('第三方类型', max_length=20, 
                                        choices=[('wechat', '微信支付'), ('alipay', '支付宝支付')],
                                        blank=True, null=True)
    third_party_trade_no = models.CharField('第三方交易号', max_length=64, blank=True, null=True)
    third_party_data = models.JSONField('第三方支付数据', default=dict, blank=True)
    
    # 支付状态
    status = models.CharField('支付状态', max_length=20,
                              choices=[
                                  ('pending', '待支付'),
                                  ('success', '支付成功'),
                                  ('failed', '支付失败'),
                                  ('refunded', '已退款'),
                              ],
                              default='pending')
    
    # 回调数据
    callback_data = models.JSONField('回调数据', default=dict, blank=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    paid_at = models.DateTimeField('支付成功时间', blank=True, null=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'orders_payment_record'
        verbose_name = '支付记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['payment_no']),
            models.Index(fields=['third_party_trade_no']),
        ]
    
    def __str__(self):
        return f'{self.payment_no} - {self.amount}'


class RefundRecord(models.Model):
    """
    退款记录表
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='refunds', verbose_name='订单')
    payment = models.ForeignKey(PaymentRecord, on_delete=models.CASCADE, verbose_name='支付记录')
    
    # 退款信息
    refund_no = models.CharField('退款单号', max_length=64, unique=True)
    refund_amount = models.DecimalField('退款金额', max_digits=10, decimal_places=2)
    refund_reason = models.TextField('退款原因')
    
    # 退款方式
    refund_method = models.CharField('退款方式', max_length=20,
                                     choices=[
                                         ('original', '原路退回'),
                                         ('balance', '退回余额'),
                                     ])
    
    # 第三方退款信息
    third_party_refund_no = models.CharField('第三方退款单号', max_length=64, blank=True, null=True)
    third_party_refund_data = models.JSONField('第三方退款数据', default=dict, blank=True)
    
    # 状态
    status = models.CharField('退款状态', max_length=20,
                              choices=[
                                  ('pending', '待审核'),
                                  ('approved', '审核通过'),
                                  ('rejected', '审核拒绝'),
                                  ('processing', '处理中'),
                                  ('completed', '已完成'),
                                  ('failed', '退款失败'),
                              ],
                              default='pending')
    
    # 审核
    auditor_id = models.IntegerField('审核人 ID', blank=True, null=True)
    audit_remark = models.TextField('审核意见', blank=True)
    audited_at = models.DateTimeField('审核时间', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    completed_at = models.DateTimeField('完成时间', blank=True, null=True)
    
    class Meta:
        db_table = 'orders_refund_record'
        verbose_name = '退款记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['refund_no']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f'{self.refund_no} - {self.refund_amount}'
