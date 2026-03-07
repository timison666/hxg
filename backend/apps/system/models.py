"""
系统管理模块 Models
"""
from django.db import models
from django.contrib.auth.models import AbstractUser


class Admin(AbstractUser):
    """
    管理员表
    继承 Django 的 AbstractUser
    """
    # 扩展字段
    phone = models.CharField('手机号', max_length=11, blank=True, null=True)
    avatar = models.URLField('头像 URL', blank=True, null=True)
    department = models.CharField('部门', max_length=50, blank=True, null=True)
    position = models.CharField('职位', max_length=50, blank=True, null=True)
    
    # 角色
    role = models.ForeignKey('Role', on_delete=models.SET_NULL, null=True, blank=True, 
                             related_name='admins', verbose_name='角色')
    
    # 状态
    is_disabled = models.BooleanField('是否禁用', default=False)
    last_login_at = models.DateTimeField('最后登录时间', blank=True, null=True)
    last_login_ip = models.GenericIPAddressField('最后登录 IP', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'system_admin'
        verbose_name = '管理员'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.username


class Role(models.Model):
    """
    角色权限表
    """
    name = models.CharField('角色名称', max_length=50)
    code = models.CharField('角色编码', max_length=50, unique=True)
    
    # 权限（JSON 格式存储）
    permissions = models.JSONField('权限配置', default=list, 
                                   help_text='如：["rooms.view", "orders.manage", ...]')
    
    # 描述
    description = models.TextField('角色描述', blank=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'system_role'
        verbose_name = '角色'
        verbose_name_plural = verbose_name
        ordering = ['id']
    
    def __str__(self):
        return self.name


class StoreConfig(models.Model):
    """
    门店配置表
    """
    # 基础信息
    store_name = models.CharField('门店名称', max_length=200)
    store_address = models.CharField('门店地址', max_length=500)
    store_phone = models.CharField('联系电话', max_length=20)
    
    # 营业时间
    business_hours_start = models.TimeField('营业开始时间', default='00:00:00')
    business_hours_end = models.TimeField('营业结束时间', default='23:59:59')
    
    # 位置
    latitude = models.DecimalField('纬度', max_digits=10, decimal_places=8, blank=True, null=True)
    longitude = models.DecimalField('经度', max_digits=11, decimal_places=8, blank=True, null=True)
    
    # 图片
    store_images = models.JSONField('门店图片', default=list, blank=True)
    logo = models.URLField('Logo URL', blank=True, null=True)
    
    # 公告
    announcement = models.TextField('门店公告', blank=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'system_store_config'
        verbose_name = '门店配置'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.store_name


class SystemConfig(models.Model):
    """
    系统配置表
    """
    # 配置键
    config_key = models.CharField('配置键', max_length=100, unique=True)
    
    # 配置值
    config_value = models.TextField('配置值')
    value_type = models.CharField('值类型', max_length=20,
                                  choices=[
                                      ('string', '字符串'),
                                      ('number', '数字'),
                                      ('boolean', '布尔'),
                                      ('json', 'JSON'),
                                      ('text', '文本'),
                                  ],
                                  default='string')
    
    # 配置描述
    title = models.CharField('配置标题', max_length=200)
    description = models.TextField('配置说明', blank=True)
    
    # 分组
    group = models.CharField('分组', max_length=50, default='default',
                             choices=[
                                 ('default', '默认'),
                                 ('booking', '预约规则'),
                                 ('payment', '支付配置'),
                                 ('wechat', '微信配置'),
                                 ('alipay', '支付宝配置'),
                                 ('tongtong', '通通锁配置'),
                                 ('tuya', '涂鸦配置'),
                             ])
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'system_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name
        ordering = ['group', 'id']
    
    def __str__(self):
        return self.title


class LoginLog(models.Model):
    """
    登录日志表
    """
    # 用户信息
    user_id = models.IntegerField('用户 ID', blank=True, null=True)
    username = models.CharField('用户名', max_length=100)
    user_type = models.CharField('用户类型', max_length=20,
                                 choices=[
                                     ('user', '普通用户'),
                                     ('admin', '管理员'),
                                 ])
    
    # 登录信息
    login_ip = models.GenericIPAddressField('登录 IP')
    login_location = models.CharField('登录地点', max_length=200, blank=True, null=True)
    login_platform = models.CharField('登录平台', max_length=50, blank=True, null=True)
    login_device = models.CharField('登录设备', max_length=100, blank=True, null=True)
    
    # 登录结果
    status = models.CharField('登录状态', max_length=20,
                              choices=[
                                  ('success', '成功'),
                                  ('failed', '失败'),
                              ],
                              default='success')
    fail_reason = models.TextField('失败原因', blank=True)
    
    # 时间
    login_time = models.DateTimeField('登录时间', auto_now_add=True)
    
    class Meta:
        db_table = 'system_login_log'
        verbose_name = '登录日志'
        verbose_name_plural = verbose_name
        ordering = ['-login_time']
        indexes = [
            models.Index(fields=['user_id', 'login_time']),
            models.Index(fields=['username', 'login_time']),
        ]
    
    def __str__(self):
        return f'{self.username} - {self.login_time}'


class OperationLog(models.Model):
    """
    操作日志表
    """
    # 操作人信息
    operator_id = models.IntegerField('操作人 ID', blank=True, null=True)
    operator_name = models.CharField('操作人名称', max_length=100)
    operator_type = models.CharField('操作人类型', max_length=20,
                                     choices=[
                                         ('user', '普通用户'),
                                         ('admin', '管理员'),
                                     ])
    
    # 操作信息
    module = models.CharField('操作模块', max_length=50,
                              choices=[
                                  ('users', '用户管理'),
                                  ('rooms', '包间管理'),
                                  ('orders', '订单管理'),
                                  ('devices', '设备管理'),
                                  ('marketing', '营销管理'),
                                  ('finance', '财务管理'),
                                  ('system', '系统管理'),
                              ])
    action = models.CharField('操作动作', max_length=50)
    method = models.CharField('请求方法', max_length=10)
    request_url = models.URLField('请求 URL')
    
    # 请求数据
    request_params = models.JSONField('请求参数', default=dict, blank=True)
    request_body = models.TextField('请求体', blank=True)
    
    # 响应数据
    response_status = models.IntegerField('响应状态码', default=200)
    response_data = models.TextField('响应数据', blank=True)
    
    # 执行信息
    execution_time = models.IntegerField('执行时长 (ms)', default=0)
    ip_address = models.GenericIPAddressField('IP 地址')
    
    # 操作结果
    status = models.CharField('操作状态', max_length=20,
                              choices=[
                                  ('success', '成功'),
                                  ('failed', '失败'),
                              ],
                              default='success')
    error_message = models.TextField('错误信息', blank=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'system_operation_log'
        verbose_name = '操作日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['module', 'created_at']),
            models.Index(fields=['operator_id', 'created_at']),
        ]
    
    def __str__(self):
        return f'{self.operator_name} - {self.action} - {self.created_at}'
