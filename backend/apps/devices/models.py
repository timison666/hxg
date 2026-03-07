"""
设备模块 Models
"""
from django.db import models
from common.constants import DeviceType, DeviceStatus


class TongtongLock(models.Model):
    """
    通通锁设备表
    """
    # 设备信息
    device_name = models.CharField('设备名称', max_length=100)
    mac_address = models.CharField('MAC 地址', max_length=50, unique=True)
    device_model = models.CharField('设备型号', max_length=50, blank=True, null=True)
    serial_number = models.CharField('设备序列号', max_length=100, blank=True, null=True)
    
    # 连接方式
    connection_type = models.CharField('连接方式', max_length=20,
                                       choices=[
                                           ('wifi', 'WiFi'),
                                           ('bluetooth', '蓝牙'),
                                           ('dual', '双模'),
                                       ],
                                       default='dual')
    
    # 状态
    status = models.CharField('设备状态', max_length=20, choices=DeviceStatus.CHOICES, default=DeviceStatus.OFFLINE)
    battery_level = models.IntegerField('电池电量', default=100)
    is_low_battery = models.BooleanField('是否低电量', default=False)
    
    # 关联包间
    room = models.OneToOneField('rooms.Room', on_delete=models.SET_NULL, null=True, blank=True, 
                                related_name='lock_device', verbose_name='关联包间')
    
    # 配置信息
    config = models.JSONField('设备配置', default=dict, blank=True)
    
    # 最后在线时间和最后操作时间
    last_online_at = models.DateTimeField('最后在线时间', blank=True, null=True)
    last_operation_at = models.DateTimeField('最后操作时间', blank=True, null=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'devices_tongtong_lock'
        verbose_name = '通通锁设备'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.device_name} - {self.mac_address}'


class TuyaRelay(models.Model):
    """
    涂鸦继电器设备表
    """
    # 设备信息
    device_name = models.CharField('设备名称', max_length=100)
    device_id = models.CharField('设备 ID', max_length=100, unique=True)
    device_model = models.CharField('设备型号', max_length=50, blank=True, null=True)
    
    # 设备类型
    relay_type = models.CharField('继电器类型', max_length=20,
                                  choices=[
                                      ('single', '单路'),
                                      ('double', '双路'),
                                      ('quad', '四路'),
                                  ],
                                  default='quad')
    
    # 控制通道（JSON 格式存储每个通道的配置）
    channels = models.JSONField('通道配置', default=list, help_text='如：[{"channel": 1, "name": "灯光", "device_type": "light"}, ...]')
    
    # 状态
    status = models.CharField('设备状态', max_length=20, choices=DeviceStatus.CHOICES, default=DeviceStatus.OFFLINE)
    
    # 关联包间
    room = models.OneToOneField('rooms.Room', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='relay_device', verbose_name='关联包间')
    
    # 配置信息
    config = models.JSONField('设备配置', default=dict, blank=True)
    
    # 最后在线时间和最后操作时间
    last_online_at = models.DateTimeField('最后在线时间', blank=True, null=True)
    last_operation_at = models.DateTimeField('最后操作时间', blank=True, null=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'devices_tuya_relay'
        verbose_name = '涂鸦继电器设备'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.device_name} - {self.device_id}'


class DeviceOperationLog(models.Model):
    """
    设备操作日志表
    """
    # 设备信息
    device_type = models.CharField('设备类型', max_length=30,
                                   choices=DeviceType.CHOICES)
    device_id = models.IntegerField('设备 ID')
    device_name = models.CharField('设备名称', max_length=100)
    
    # 操作信息
    operation_type = models.CharField('操作类型', max_length=50,
                                      choices=[
                                          ('unlock', '开锁'),
                                          ('lock', '锁定'),
                                          ('turn_on', '开启设备'),
                                          ('turn_off', '关闭设备'),
                                          ('set_timer', '设置定时'),
                                          ('query_status', '查询状态'),
                                          ('other', '其他'),
                                      ])
    operation_result = models.CharField('操作结果', max_length=20,
                                        choices=[
                                            ('success', '成功'),
                                            ('failed', '失败'),
                                            ('timeout', '超时'),
                                        ],
                                        default='success')
    
    # 操作详情
    description = models.TextField('操作描述', blank=True)
    request_data = models.JSONField('请求数据', default=dict, blank=True)
    response_data = models.JSONField('响应数据', default=dict, blank=True)
    
    # 关联信息
    room_id = models.IntegerField('包间 ID', blank=True, null=True)
    order_id = models.CharField('关联订单号', max_length=64, blank=True, null=True)
    operator_id = models.IntegerField('操作人 ID', blank=True, null=True)
    operator_type = models.CharField('操作人类型', max_length=20,
                                     choices=[
                                         ('user', '用户'),
                                         ('admin', '管理员'),
                                         ('system', '系统'),
                                     ],
                                     default='system')
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'devices_operation_log'
        verbose_name = '设备操作日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['device_type', 'device_id']),
            models.Index(fields=['room_id', 'created_at']),
            models.Index(fields=['order_id']),
        ]
    
    def __str__(self):
        return f'{self.device_name} - {self.operation_type} - {self.created_at}'


class DeviceAlert(models.Model):
    """
    设备告警表
    """
    # 设备信息
    device_type = models.CharField('设备类型', max_length=30, choices=DeviceType.CHOICES)
    device_id = models.IntegerField('设备 ID')
    device_name = models.CharField('设备名称', max_length=100)
    
    # 告警信息
    alert_type = models.CharField('告警类型', max_length=50,
                                  choices=[
                                      ('offline', '设备离线'),
                                      ('low_battery', '低电量'),
                                      ('operation_failed', '操作失败'),
                                      ('abnormal_status', '状态异常'),
                                      ('other', '其他'),
                                  ])
    alert_level = models.CharField('告警级别', max_length=20,
                                   choices=[
                                       ('info', '提示'),
                                       ('warning', '警告'),
                                       ('error', '错误'),
                                       ('critical', '严重'),
                                   ],
                                   default='warning')
    
    # 告警内容
    title = models.CharField('告警标题', max_length=200)
    message = models.TextField('告警内容')
    
    # 状态
    status = models.CharField('处理状态', max_length=20,
                              choices=[
                                  ('pending', '待处理'),
                                  ('processing', '处理中'),
                                  ('resolved', '已解决'),
                                  ('ignored', '已忽略'),
                              ],
                              default='pending')
    
    # 处理信息
    handler_id = models.IntegerField('处理人 ID', blank=True, null=True)
    handle_remark = models.TextField('处理备注', blank=True)
    handled_at = models.DateTimeField('处理时间', blank=True, null=True)
    
    # 关联信息
    room_id = models.IntegerField('包间 ID', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'devices_alert'
        verbose_name = '设备告警'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'alert_level']),
            models.Index(fields=['device_type', 'device_id']),
        ]
    
    def __str__(self):
        return f'{self.title} - {self.status}'
