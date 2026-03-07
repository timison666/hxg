# 棋牌室预约管理系统 - 后端服务

## 项目简介

单门店自助棋牌室预约管理系统后端服务，基于 Python Django + DRF 开发。

### 核心功能

- **用户管理**: 微信登录、会员体系、储值积分
- **包间管理**: 包间信息、状态监控、价格策略
- **订单管理**: 预约下单、支付结算、退款处理
- **设备管理**: 通通锁门禁控制、涂鸦继电器设备联动
- **营销管理**: 优惠券、活动、商品销售
- **系统管理**: 权限控制、日志记录、数据备份

## 技术栈

- **框架**: Django 4.2.7 + Django REST Framework 3.14.0
- **数据库**: MySQL 8.0+
- **缓存**: Redis 7.0+
- **任务队列**: Celery 5.3.4
- **API 文档**: Swagger/OpenAPI (drf-yasg)
- **认证**: JWT (djangorestframework-simplejwt)

## 快速开始

### 1. 环境要求

- Python 3.9+
- MySQL 8.0+
- Redis 7.0+

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 激活虚拟环境（Linux/Mac）
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env`，并修改相应配置：

```bash
cp .env.example .env
```

主要配置项：
- 数据库连接信息
- Redis 连接信息
- 微信小程序配置
- 支付宝配置
- 通通锁配置
- 涂鸦智能配置

### 4. 数据库初始化

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 执行迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级管理员
python manage.py createsuperuser

# 导入初始数据（可选）
python manage.py loaddata initial_data.json
```

### 5. 运行服务

```bash
# 开发模式运行
python manage.py runserver 0.0.0.0:8000

# 启动 Celery Worker
celery -A chess_card_room worker -l info

# 启动 Celery Beat（定时任务）
celery -A chess_card_room beat -l info
```

访问 http://localhost:8000/admin 进入管理后台

## 目录结构

```
backend/
├── chess_card_room/          # 项目配置
│   ├── settings.py          # 全局配置
│   ├── urls.py              # URL 路由
│   ├── celery.py            # Celery 配置
│   └── wsgi.py              # WSGI 入口
├── apps/                     # 应用模块
│   ├── users/               # 用户管理
│   ├── rooms/               # 包间管理
│   ├── orders/              # 订单管理
│   ├── devices/             # 设备管理
│   ├── marketing/           # 营销管理
│   └── system/              # 系统管理
├── common/                   # 公共模块
│   ├── utils.py             # 工具函数
│   ├── exceptions.py        # 异常处理
│   └── constants.py         # 常量定义
├── requirements.txt          # 依赖包
├── manage.py                 # Django 管理脚本
└── README.md                 # 项目文档
```

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- Admin: http://localhost:8000/admin/

## 主要接口

### 用户接口
- `POST /api/users/login/` - 登录
- `GET /api/users/profile/` - 获取个人信息
- `PUT /api/users/profile/` - 更新个人信息

### 包间接口
- `GET /api/rooms/` - 包间列表
- `GET /api/rooms/{id}/` - 包间详情
- `POST /api/rooms/` - 新增包间（管理端）

### 订单接口
- `POST /api/orders/` - 创建订单
- `GET /api/orders/{id}/` - 订单详情
- `POST /api/orders/{id}/pay/` - 支付订单
- `POST /api/orders/{id}/unlock/` - 开锁

### 设备接口
- `GET /api/devices/` - 设备列表
- `POST /api/devices/{id}/control/` - 设备控制
- `POST /api/devices/lock/unlock/` - 开锁

## 部署说明

### 生产环境部署

使用 Nginx + Gunicorn 部署：

```bash
# 安装 Gunicorn
pip install gunicorn

# 启动 Gunicorn
gunicorn chess_card_room.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

Nginx 配置示例：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/static/;
    }

    location /media/ {
        alias /path/to/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 开发规范

### 代码风格
遵循 PEP 8 规范，使用 Black 格式化代码

### Git 提交规范
```
feat: 新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式调整
refactor: 重构代码
test: 测试相关
chore: 构建/工具链相关
```

## 常见问题

### Q: 如何重置密码？
A: 使用 Django shell 或 admin 后台重置

### Q: 数据库迁移失败？
A: 检查数据库连接，确保 MySQL 服务正常运行

## 许可证

Copyright © 2026 棋牌室预约管理系统

## 联系方式

技术支持：admin@chessroom.com
