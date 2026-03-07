# 通用常量定义


class RoomStatus:
    """包间状态"""
    AVAILABLE = 'available'      # 空闲
    BOOKED = 'booked'           # 已预约
    OCCUPIED = 'occupied'       # 占用中
    MAINTENANCE = 'maintenance'  # 故障/维护
    
    CHOICES = (
        (AVAILABLE, '空闲'),
        (BOOKED, '已预约'),
        (OCCUPIED, '占用中'),
        (MAINTENANCE, '故障'),
    )


class OrderStatus:
    """订单状态"""
    PENDING_PAYMENT = 'pending_payment'    # 待支付
    PAID = 'paid'                         # 已支付（待使用）
    IN_USE = 'in_use'                     # 使用中
    COMPLETED = 'completed'               # 已完成
    CANCELLED = 'cancelled'               # 已取消
    REFUNDING = 'refunding'               # 退款中
    REFUNDED = 'refunded'                 # 已退款
    
    CHOICES = (
        (PENDING_PAYMENT, '待支付'),
        (PAID, '已支付'),
        (IN_USE, '使用中'),
        (COMPLETED, '已完成'),
        (CANCELLED, '已取消'),
        (REFUNDING, '退款中'),
        (REFUNDED, '已退款'),
    )


class PaymentMethod:
    """支付方式"""
    WECHAT = 'wechat'         # 微信支付
    ALIPAY = 'alipay'         # 支付宝支付
    BALANCE = 'balance'       # 储值余额
    MIXED = 'mixed'          # 混合支付
    
    CHOICES = (
        (WECHAT, '微信支付'),
        (ALIPAY, '支付宝支付'),
        (BALANCE, '储值余额'),
        (MIXED, '混合支付'),
    )


class MemberLevel:
    """会员等级"""
    NORMAL = 'normal'     # 普通会员
    SILVER = 'silver'     # 银卡会员
    GOLD = 'gold'         # 金卡会员
    BLACK = 'black'       # 黑金卡会员
    
    CHOICES = (
        (NORMAL, '普通会员'),
        (SILVER, '银卡会员'),
        (GOLD, '金卡会员'),
        (BLACK, '黑金卡会员'),
    )


class DeviceType:
    """设备类型"""
    TONGTONG_LOCK = 'tongtong_lock'    # 通通锁
    TUYA_RELAY = 'tuya_relay'         # 涂鸦继电器
    
    CHOICES = (
        (TONGTONG_LOCK, '通通锁'),
        (TUYA_RELAY, '涂鸦继电器'),
    )


class DeviceStatus:
    """设备状态"""
    ONLINE = 'online'      # 在线
    OFFLINE = 'offline'    # 离线
    FAULT = 'fault'       # 故障
    
    CHOICES = (
        (ONLINE, '在线'),
        (OFFLINE, '离线'),
        (FAULT, '故障'),
    )


class CouponType:
    """优惠券类型"""
    DISCOUNT = 'discount'       # 折扣券
    CASH = 'cash'              # 满减券
    NO_THRESHOLD = 'no_threshold'  # 无门槛券
    
    CHOICES = (
        (DISCOUNT, '折扣券'),
        (CASH, '满减券'),
        (NO_THRESHOLD, '无门槛券'),
    )


class CouponStatus:
    """优惠券状态"""
    UNUSED = 'unused'      # 未使用
    USED = 'used'         # 已使用
    EXPIRED = 'expired'   # 已过期
    
    CHOICES = (
        (UNUSED, '未使用'),
        (USED, '已使用'),
        (EXPIRED, '已过期'),
    )


class MessageType:
    """消息类型"""
    BOOKING = 'booking'       # 预约消息
    ORDER = 'order'          # 订单消息
    MEMBER = 'member'        # 会员消息
    SYSTEM = 'system'        # 系统消息
    
    CHOICES = (
        (BOOKING, '预约通知'),
        (ORDER, '订单通知'),
        (MEMBER, '会员通知'),
        (SYSTEM, '系统通知'),
    )


class Gender:
    """性别"""
    MALE = 'male'
    FEMALE = 'female'
    UNKNOWN = 'unknown'
    
    CHOICES = (
        (MALE, '男'),
        (FEMALE, '女'),
        (UNKNOWN, '未知'),
    )
