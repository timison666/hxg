# 数据库迁移指南

## 重要提示

本项目的数据库模型已全部创建完成，请按照以下步骤执行数据库迁移：

## 第一步：准备工作

### 1. 确保已安装必需软件
- Python 3.9+
- MySQL 8.0+
- Redis 7.0+

### 2. 激活虚拟环境

```powershell
cd d:\QP\backend
venv\Scripts\activate
```

### 3. 安装依赖（如果还未安装）

```powershell
pip install -r requirements.txt
```

如果遇到 `mysqlclient` 安装失败，请参考 QUICKSTART.md 中的解决方案。

## 第二步：配置数据库连接

编辑 `d:\QP\backend\.env` 文件，确保以下配置正确：

```ini
DB_NAME=chess_card_room
DB_USER=root
DB_PASSWORD=你的 MySQL 密码
DB_HOST=127.0.0.1
DB_PORT=3306
```

## 第三步：创建数据库

### 方式 1: 使用 MySQL 命令行

```bash
mysql -u root -p
```

执行 SQL：

```sql
CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 方式 2: 使用 Navicat/MySQL Workbench 等工具

图形化界面创建数据库 `chess_card_room`，字符集选择 `utf8mb4`。

## 第四步：执行 Django 迁移

```powershell
# 在 backend 目录下执行
python manage.py makemigrations users
python manage.py makemigrations rooms
python manage.py makemigrations orders
python manage.py makemigrations devices
python manage.py makemigrations marketing
python manage.py makemigrations system

# 应用所有迁移
python manage.py migrate

# 查看迁移 SQL（可选）
python manage.py sqlmigrate users 0001_initial
```

## 第五步：导入初始数据

### 方式 1: 使用 MySQL 命令行

```bash
mysql -u root -p chess_card_room < d:\QP\backend\sql\init_data.sql
```

### 方式 2: 手动导入

打开 `d:\QP\backend\sql\init_data.sql` 文件，复制内容到 MySQL 客户端执行。

## 第六步：创建超级管理员

```powershell
python manage.py createsuperuser
```

按提示输入：
- 用户名：admin
- 邮箱：admin@chessroom.com
- 密码：（输入两次，不会显示）

## 第七步：验证数据库

### 检查表是否创建成功

```sql
USE chess_card_room;
SHOW TABLES;
```

应该看到以下表：
- users_user
- users_member_wallet
- users_member_level_config
- users_coupon_template
- users_coupon
- rooms_room
- rooms_room_type
- rooms_room_price_rule
- rooms_room_booking
- rooms_room_status_log
- orders_order
- orders_order_item
- orders_payment_record
- orders_refund_record
- devices_tongtong_lock
- devices_tuya_relay
- devices_operation_log
- devices_alert
- marketing_activity
- marketing_product
- marketing_stock_log
- marketing_recharge_rule
- system_admin
- system_role
- system_store_config
- system_config
- system_login_log
- system_operation_log
- django_migrations
- auth_group
- auth_permission
- django_content_type
- django_admin_log

### 检查初始数据

```sql
-- 查看会员等级配置
SELECT * FROM users_member_level_config;

-- 查看门店配置
SELECT * FROM system_store_config;

-- 查看系统配置
SELECT * FROM system_config;
```

## 第八步：测试连接

```powershell
# 启动 Django 开发服务器
python manage.py runserver 0.0.0.0:8000

# 访问管理后台
http://localhost:8000/admin/

# 使用创建的超级管理员账号登录
```

## 常见问题

### Q1: makemigrations 报错

**错误**: "You are trying to add a non-nullable field..."

**解决**: 
```powershell
# 删除所有 migration 文件（除了__init__.py）
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete

# 重新生成
python manage.py makemigrations
```

### Q2: migrate 失败

**错误**: "Access denied for user 'root'@'localhost'"

**解决**:
1. 检查 `.env` 中的数据库用户名密码是否正确
2. 确认 MySQL 服务是否运行
3. 检查用户权限：`GRANT ALL ON chess_card_room.* TO 'root'@'localhost';`

### Q3: 表不存在

**错误**: "Table 'chess_card_room.xxx' doesn't exist"

**解决**:
1. 确认已执行 `python manage.py migrate`
2. 检查数据库名称是否正确

### Q4: mysqlclient 安装失败

参考 QUICKSTART.md 中的替代方案：
```powershell
pip install pymysql
```

然后在 `chess_card_room/__init__.py` 中添加：
```python
import pymysql
pymysql.install_as_MySQLdb()
```

## 下一步

数据库迁移完成后，继续实施：
- 阶段三：硬件对接开发（通通锁、涂鸦智能）
- 阶段四：管理端功能开发

---

**当前进度**: 阶段二（数据库设计）已完成  
**预计时间**: 数据库迁移约需 5-10 分钟
