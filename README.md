# 棋牌室预约管理系统

## 项目简介

单门店自助棋牌室预约管理系统，实现无人值守、智能管控、便捷高效的棋牌室自助运营。系统包含管理端（Web）、用户端（微信小程序）和后端服务（Django）。

### 核心功能

- **用户端小程序**: 预约下单、在线支付、自助开锁、会员管理
- **管理端 Web**: 包间管理、订单管理、设备监控、会员管理、财务统计
- **后端服务**: RESTful API、硬件对接（通通锁、涂鸦智能）、支付集成
- **硬件联动**: 门禁控制、灯光空调自动控制、设备状态实时监控

## 技术栈

### 后端 (backend/)
- **框架**: Django 4.2.7 + Django REST Framework 3.14.0
- **数据库**: MySQL 8.0+
- **缓存**: Redis 7.0+
- **任务队列**: Celery 5.3.4
- **认证**: JWT

### 管理端 (admin/)
- **框架**: Vue 3.3.8 + Vite 5.0.4
- **UI 库**: Element Plus 2.4.4
- **状态管理**: Pinia 2.1.7
- **路由**: Vue Router 4.2.5
- **HTTP**: Axios 1.6.2
- **图表**: ECharts 5.4.3

### 用户端 (miniprogram/)
- **框架**: uni-app (Vue 3)
- **UI 库**: uView UI
- **状态管理**: Pinia
- **HTTP**: luch-request

### 硬件对接
- **通通锁**: 蓝牙/WiFi 双模门禁控制
- **涂鸦智能**: IoT 设备控制（灯光、空调、插座）

## 目录结构

```
QP/
├── backend/              # 后端服务
│   ├── chess_card_room/ # Django 项目配置
│   ├── apps/            # 应用模块（用户、包间、订单、设备、营销、系统）
│   ├── common/          # 公共模块（工具、异常、常量）
│   ├── requirements.txt # Python 依赖
│   └── README.md        # 后端文档
├── admin/               # 管理端 Web
│   ├── src/            # 源代码
│   │   ├── api/        # API 接口
│   │   ├── views/      # 页面组件
│   │   ├── components/ # 公共组件
│   │   ├── router/     # 路由配置
│   │   ├── stores/     # 状态管理
│   │   └── utils/      # 工具函数
│   ├── package.json    # Node 依赖
│   └── README.md       # 管理端文档
├── miniprogram/        # 用户端小程序
│   ├── pages/         # 页面
│   ├── components/    # 组件
│   ├── static/        # 静态资源
│   ├── store/         # 状态管理
│   ├── utils/         # 工具函数
│   └── README.md      # 小程序文档
└── README.md          # 本文件
```

## 快速开始

### 环境准备

#### 必需软件
1. **Python 3.9+** - [下载地址](https://www.python.org/downloads/)
2. **Node.js 18+** - [下载地址](https://nodejs.org/)
3. **MySQL 8.0+** - [下载地址](https://dev.mysql.com/downloads/mysql/)
4. **Redis 7.0+** - [下载地址](https://redis.io/download)
5. **微信开发者工具** - [下载地址](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)

### 1. 后端服务部署

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 激活虚拟环境（Linux/Mac）
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件
cp .env.example .env

# 编辑 .env 文件，配置数据库和其他密钥
# 重要：修改数据库连接信息、微信小程序配置、支付配置等

# 创建数据库
mysql -u root -p -e "CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 执行数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级管理员
python manage.py createsuperuser

# 启动 Django 服务（开发模式）
python manage.py runserver 0.0.0.0:8000

# 启动 Celery Worker（另开终端）
celery -A chess_card_room worker -l info

# 启动 Celery Beat 定时任务（另开终端）
celery -A chess_card_room beat -l info
```

访问 http://localhost:8000/admin 进入管理后台

### 2. 管理端 Web 部署

```bash
# 进入管理端目录
cd admin

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 访问 http://localhost:5173
# 默认账号密码请联系管理员获取

# 构建生产版本
npm run build
```

### 3. 用户端小程序部署

```bash
# 进入小程序目录
cd miniprogram

# 安装依赖
npm install

# 使用 HBuilderX 打开项目
# 或使用命令行运行（需要安装 uni-app CLI）
# npm run dev:mp-weixin

# 编译完成后，使用微信开发者工具打开 dist/dev/mp-weixin 目录
# 在微信开发者工具中配置 AppID
```

## 配置说明

### 后端配置 (.env)

```ini
# 数据库配置
DB_NAME=chess_card_room
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306

# Redis 配置
REDIS_HOST=127.0.0.1
REDIS_PORT=6379

# 微信小程序配置
WECHAT_APPID=your_appid
WECHAT_SECRET=your_secret
WECHAT_MCH_ID=your_merchant_id
WECHAT_API_KEY=your_api_key

# 支付宝配置
ALIPAY_APPID=your_appid
ALIPAY_PRIVATE_KEY=your_private_key
ALIPAY_PUBLIC_KEY=alipay_public_key

# 通通锁配置
TONGTONG_APP_KEY=your_app_key
TONGTONG_APP_SECRET=your_app_secret

# 涂鸦智能配置
TUYA_ACCESS_ID=your_access_id
TUYA_ACCESS_SECRET=your_access_secret
```

### 小程序配置

在 `miniprogram/manifest.json` 中配置微信小程序 AppID:

```json
{
  "mp-weixin": {
    "appid": "your_wechat_appid",
    "setting": {
      "urlCheck": false
    }
  }
}
```

## 硬件设备配置

### 1. 通通锁配置

1. 注册 [通通锁开放平台](https://www.tongtong.ai/)
2. 创建应用，获取 AppKey 和 AppSecret
3. 购买通通锁设备，绑定到应用
4. 在管理端添加设备，输入 MAC 地址

### 2. 涂鸦智能配置

1. 注册 [涂鸦智能开放平台](https://www.tuya.com/)
2. 创建云项目，获取 Access ID 和 Access Secret
3. 购买涂鸦继电器设备，配网绑定
4. 在管理端添加设备，输入设备 ID

## 主要功能模块

### 管理端功能

- **运营概览**: 数据看板、包间状态、设备监控、订单提醒
- **包间管理**: 包间 CRUD、价格策略、状态管理、清洁任务
- **订单管理**: 订单列表、订单详情、退款审核、订单统计
- **设备管理**: 设备列表、远程控制、状态监控、日志查询
- **会员管理**: 会员列表、储值管理、积分管理、等级管理
- **营销管理**: 优惠券、活动管理、商品管理
- **财务统计**: 营收统计、支出管理、财务报表、提现管理
- **系统设置**: 门店信息、权限管理、预约规则、支付配置

### 用户端功能

- **首页**: 包间列表、筛选搜索、活动展示
- **预约**: 包间详情、时段选择、费用计算、在线支付
- **订单**: 订单列表、订单详情、开锁、续费、加购、结算
- **会员**: 会员中心、储值充值、积分查询、优惠券
- **消息**: 预约通知、订单通知、系统消息

## API 文档

启动后端服务后访问：
- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **Admin**: http://localhost:8000/admin/

## 常见问题

### Q: 数据库迁移失败？
A: 检查 MySQL 服务是否运行，数据库是否创建，.env 中的数据库配置是否正确。

### Q: 小程序无法登录？
A: 检查微信小程序 AppID、AppSecret 配置是否正确，后端服务是否正常运行。

### Q: 设备无法连接？
A: 检查设备是否通电、网络连接正常，设备 ID/MAC 地址是否正确录入系统。

### Q: 支付失败？
A: 检查微信支付/支付宝支付配置，商户号、API Key 是否正确。

## 开发规范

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

### 代码风格

- 后端：遵循 PEP 8 规范
- 前端：遵循 ESLint + Prettier 规范

## 部署上线

### 生产环境部署

详见各子项目的部署文档：
- [后端部署指南](backend/README.md)
- [管理端部署指南](admin/README.md)
- [小程序发布指南](miniprogram/README.md)

## 许可证

Copyright © 2026 棋牌室预约管理系统

## 联系方式

技术支持：admin@chessroom.com

---

**注意**: 本项目为商业系统，请勿用于非法用途。使用时请遵守当地法律法规。
