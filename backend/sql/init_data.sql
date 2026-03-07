# 数据库初始化 SQL 脚本

-- 创建数据库（如果尚未创建）
-- CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE chess_card_room;

-- 插入初始会员等级配置
INSERT INTO `users_member_level_config` (`level`, `name`, `min_recharge`, `discount`, `growth_multiplier`, `birthday_free`, `free_tea`, `priority_booking`, `exclusive_service`, `description`, `is_active`) VALUES
('normal', '普通会员', 0.00, 0.95, 1.0, 0, 0, 0, 0, '免费注册，享基础折扣', 1),
('silver', '银卡会员', 300.00, 0.90, 1.2, 1, 0, 0, 0, '充值 300 元升级，享 9 折优惠', 1),
('gold', '金卡会员', 1000.00, 0.85, 1.5, 1, 1, 0, 0, '充值 1000 元升级，享 8.5 折优惠', 1),
('black', '黑金卡会员', 3000.00, 0.80, 2.0, 1, 1, 1, 1, '充值 3000 元升级，享 8 折优惠', 1);

-- 插入默认超级管理员（密码需要 Django 生成，这里仅做示例）
-- 实际使用时请通过 createsuperuser 命令创建
-- INSERT INTO `system_admin` (`username`, `password`, `email`, `is_staff`, `is_superuser`) VALUES
-- ('admin', 'pbkdf2_sha256$xxx', 'admin@chessroom.com', 1, 1);

-- 插入默认门店配置
INSERT INTO `system_store_config` (`store_name`, `store_address`, `store_phone`, `business_hours_start`, `business_hours_end`, `is_active`) VALUES
('棋牌室总店', 'XX 省 XX 市 XX 区 XX 路 XX 号', '400-XXX-XXXX', '00:00:00', '23:59:59', 1);

-- 插入系统配置
INSERT INTO `system_config` (`config_key`, `config_value`, `value_type`, `title`, `description`, `group`, `is_active`) VALUES
('booking_advance_days', '7', 'number', '可提前预约天数', '用户最多可提前多少天预约', 'booking', 1),
('booking_lock_minutes', '30', 'number', '锁房时间（分钟）', '预约后未支付的锁房时长', 'booking', 1),
('points_per_yuan', '1', 'number', '消费积分规则', '每消费 1 元获得的积分', 'default', 1),
('points_value', '0.01', 'number', '积分抵扣价值', '1 积分等于多少元', 'default', 1);

COMMIT;
