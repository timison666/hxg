"""
营销模块 Models
"""
from django.db import models


class Activity(models.Model):
    """
    活动表
    """
    # 活动信息
    title = models.CharField('活动标题', max_length=200)
    activity_type = models.CharField('活动类型', max_length=30,
                                     choices=[
                                         ('recharge', '储值满赠'),
                                         ('discount', '会员折扣'),
                                         ('newbie', '新人福利'),
                                         ('holiday', '节日活动'),
                                         ('other', '其他'),
                                     ])
    
    # 活动内容
    description = models.TextField('活动描述')
    content = models.JSONField('活动内容', default=dict, help_text='如：{"recharge_rules": [{"min_amount": 500, "bonus": 50}, ...]}')
    
    # 活动图片
    cover_image = models.URLField('封面图片 URL', blank=True, null=True)
    images = models.JSONField('图片列表', default=list, blank=True)
    
    # 有效期
    start_time = models.DateTimeField('开始时间')
    end_time = models.DateTimeField('结束时间')
    
    # 参与条件
    min_level = models.CharField('最低会员等级', max_length=20, default='normal')
    user_limit = models.IntegerField('参与人数限制', default=0)  # 0 表示不限制
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'marketing_activity'
        verbose_name = '活动'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Product(models.Model):
    """
    商品表（零食、饮料等）
    """
    # 商品信息
    name = models.CharField('商品名称', max_length=100)
    code = models.CharField('商品编码', max_length=50, unique=True)
    category = models.CharField('分类', max_length=50,
                                choices=[
                                    ('snack', '零食'),
                                    ('drink', '饮料'),
                                    ('food', '食品'),
                                    ('other', '其他'),
                                ])
    
    # 价格
    price = models.DecimalField('售价', max_digits=8, decimal_places=2)
    cost_price = models.DecimalField('成本价', max_digits=8, decimal_places=2, blank=True, null=True)
    
    # 库存
    stock = models.IntegerField('库存数量', default=0)
    stock_warning = models.IntegerField('库存预警值', default=10)
    is_stock_warning = models.BooleanField('是否库存预警', default=False)
    
    # 商品图片
    cover_image = models.URLField('商品图片 URL', blank=True, null=True)
    images = models.JSONField('图片列表', default=list, blank=True)
    
    # 描述
    description = models.TextField('商品描述', blank=True)
    
    # 排序
    sort_order = models.IntegerField('排序', default=0)
    
    # 状态
    is_active = models.BooleanField('是否上架', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'marketing_product'
        verbose_name = '商品'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'id']
    
    def __str__(self):
        return self.name


class StockLog(models.Model):
    """
    库存变动日志表
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_logs', verbose_name='商品')
    
    # 库存变化
    change_quantity = models.IntegerField('变化数量')  # 正数增加，负数减少
    before_stock = models.IntegerField('变动前库存')
    after_stock = models.IntegerField('变动后库存')
    
    # 变动原因
    reason_type = models.CharField('变动类型', max_length=30,
                                   choices=[
                                       ('purchase', '采购入库'),
                                       ('sale', '销售出库'),
                                       ('return', '退货入库'),
                                       ('damage', '报损出库'),
                                       ('manual', '手动调整'),
                                   ])
    description = models.TextField('变动描述', blank=True)
    
    # 关联单据
    order_id = models.CharField('关联订单号', max_length=64, blank=True, null=True)
    operator_id = models.IntegerField('操作人 ID', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'marketing_stock_log'
        verbose_name = '库存变动日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['product', 'created_at']),
            models.Index(fields=['order_id']),
        ]
    
    def __str__(self):
        return f'{self.product.name} - 库存变化：{self.change_quantity}'


class RechargeRule(models.Model):
    """
    储值满赠规则表
    """
    # 规则名称
    name = models.CharField('规则名称', max_length=100)
    
    # 充值金额要求
    min_amount = models.DecimalField('最低充值金额', max_digits=10, decimal_places=2)
    
    # 赠送金额
    bonus_amount = models.DecimalField('赠送金额', max_digits=10, decimal_places=2)
    bonus_percentage = models.DecimalField('赠送比例', max_digits=5, decimal_places=2, default=0)  # 百分比
    
    # 优先级（金额越高优先级越高）
    priority = models.IntegerField('优先级', default=0)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'marketing_recharge_rule'
        verbose_name = '储值满赠规则'
        verbose_name_plural = verbose_name
        ordering = ['-min_amount']
    
    def __str__(self):
        return f'充{self.min_amount}送{self.bonus_amount}'
