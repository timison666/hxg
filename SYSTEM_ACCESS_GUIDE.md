# 系统访问指南 - 快速开始

## 🚀 方式一：本地开发环境（推荐用于功能测试）

### 方法 A：一键启动（最简单）

**双击运行：**
```
d:\QP\start-dev.bat
```

**等待 30 秒**，服务会自动启动完成！

**访问地址：**
- 🌐 后端 API：http://localhost:8000
- 📖 API 文档：http://localhost:8000/api/docs/
- 💻 管理后台：http://localhost:5173/admin
- 🎯 Django Admin：http://localhost:8000/admin

---

### 方法 B：手动启动

#### 1. 启动后端服务

```powershell
# 打开 PowerShell
cd d:\QP\backend

# 激活虚拟环境
venv\Scripts\activate

# 启动 Django
python manage.py runserver 0.0.0.0:8000
```

**保持窗口打开**

#### 2. 启动管理端

```powershell
# 打开新的 PowerShell 窗口
cd d:\QP\admin

# 启动开发服务器
npm run dev
```

**保持窗口打开**

#### 3. 启动 Celery（可选）

```powershell
# 打开新的 PowerShell 窗口
cd d:\QP\backend
venv\Scripts\activate

# 启动 Celery Worker
celery -A chess_card_room worker -l info
```

---

## 🌐 方式二：生产环境（阿里云服务器）

### 访问地址

| 服务 | 地址 | 状态 |
|------|------|------|
| **网站首页** | https://zzlm.gz.cn | ⚠️ 需部署 |
| **管理后台** | https://zzlm.gz.cn/admin | ⚠️ 需部署 |
| **API 文档** | https://zzlm.gz.cn/api/docs/ | ⚠️ 需部署 |
| **小程序** | 微信扫码 | ⚠️ 需部署 |

### 服务器信息

- **公网 IP**: 182.92.187.104
- **域名**: zzlm.gz.cn
- **系统**: Ubuntu 22.04
- **用户**: root
- **密码**: Aa@5201314

### 快速部署

```bash
# SSH 登录
ssh root@182.92.187.104
# 密码：Aa@5201314

# 下载并执行部署脚本
cd /root
wget https://raw.githubusercontent.com/timison666/hxg/main/deploy.sh
chmod +x deploy.sh
./deploy.sh
```

**等待 10-15 分钟**，部署完成后即可访问！

---

## 📱 方式三：小程序预览

### 本地开发预览

#### 1. 使用 HBuilderX

```
1. 下载 HBuilderX: https://www.dcloud.io/hbuilderx.html
2. 安装完成后打开
3. 文件 → 打开目录 → 选择 d:\QP\miniprogram
4. 运行 → 运行到小程序模拟器 → 微信开发者工具
```

#### 2. 使用微信开发者工具

```
1. 下载微信开发者工具
2. 导入项目：d:\QP\miniprogram
3. 配置 AppID（测试账号）
4. 编译运行
```

### 真机预览

```
1. 在 HBuilderX 中运行到微信开发者工具
2. 在微信开发者工具中点击"预览"
3. 使用微信扫码
4. 在真机上测试
```

---

## 🎯 快速体验指南

### 1. 管理后台体验

**访问：** http://localhost:5173/admin

**登录：**
- 用户名：admin
- 密码：Admin@123456

**体验流程：**
```
1. 登录管理后台
   ↓
2. 查看首页数据看板
   ↓
3. 进入"包间管理" → "新增包间"
   ↓
4. 填写包间信息（名称、类型、价格）
   ↓
5. 保存后查看包间列表
   ↓
6. 进入"订单管理"查看订单
   ↓
7. 进入"设备管理"添加门锁设备
```

---

### 2. API 接口测试

**访问：** http://localhost:8000/api/docs/

**测试接口：**

#### 登录接口
```
POST /api/auth/login/
Body: {
  "username": "admin",
  "password": "Admin@123456"
}
Response: {
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### 查询包间列表
```
GET /api/rooms/
Headers: {
  "Authorization": "Bearer YOUR_TOKEN"
}
```

#### 创建订单
```
POST /api/orders/
Headers: {
  "Authorization": "Bearer YOUR_TOKEN"
}
Body: {
  "room_id": 1,
  "booking_date": "2026-03-08",
  "start_time": "14:00",
  "end_time": "16:00"
}
```

---

### 3. Django Admin 后台

**访问：** http://localhost:8000/admin

**登录：**
- 用户名：admin
- 密码：Admin@123456

**功能：**
- 用户管理
- 包间管理
- 订单管理
- 设备管理
- 营销管理
- 系统设置

---

## 📊 系统功能架构图

```
棋牌室预约管理系统
│
├─ 管理端 Web（Vue3 + Element Plus）
│   ├─ 首页（数据看板、包间状态、订单提醒）
│   ├─ 包间管理（CRUD、价格策略、状态管理）
│   ├─ 订单管理（订单处理、退款审核、统计）
│   ├─ 会员管理（会员信息、储值、积分）
│   ├─ 设备管理（通通锁、涂鸦智能、日志）
│   ├─ 营销管理（优惠券、活动、商品）
│   ├─ 财务统计（营收、订单、会员统计）
│   └─ 系统设置（门店配置、权限、规则）
│
├─ 用户端小程序（uni-app）
│   ├─ 首页（包间列表、筛选搜索）
│   ├─ 预约订房（选择时段、确认订单、支付）
│   ├─ 订单中心（订单列表、详情、操作）
│   ├─ 自助服务（开锁、设备控制、呼叫）
│   ├─ 会员中心（个人信息、钱包、储值）
│   └─ 消息中心（系统通知、优惠信息）
│
└─ 后端 API（Django + DRF）
    ├─ 认证模块（登录、注册、JWT）
    ├─ 包间模块（CRUD、状态、价格）
    ├─ 订单模块（订单、支付、退款）
    ├─ 会员模块（会员、钱包、等级）
    ├─ 设备模块（通通锁、涂鸦智能）
    ├─ 营销模块（优惠券、活动）
    └─ 统计模块（营收、订单、会员）
```

---

## 🔑 默认账号汇总

### 管理后台
- **地址**: http://localhost:5173/admin
- **用户名**: admin
- **密码**: Admin@123456

### Django Admin
- **地址**: http://localhost:8000/admin
- **用户名**: admin
- **密码**: Admin@123456

### 测试用户（需手动创建）
- **用户名**: test001
- **密码**: Test@123456
- **手机号**: 13800138000

---

## ⚠️ 常见问题

### Q1: 端口被占用

**错误：** `Address already in use`

**解决：**
```bash
# Windows 查看占用端口的进程
netstat -ano | findstr :8000
taskkill /F /PID <PID>

# 或使用其他端口
python manage.py runserver 0.0.0.0:8080
```

### Q2: npm 依赖未安装

**错误：** `npm: command not found`

**解决：**
1. 安装 Node.js: https://nodejs.org/
2. 安装依赖：`npm install`

### Q3: Python 虚拟环境问题

**错误：** `venv\Scripts\activate: 无法加载脚本`

**解决：**
```powershell
# 以管理员身份运行 PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# 或手动激活
d:\QP\backend\venv\Scripts\activate
```

### Q4: 数据库连接失败

**错误：** `Can't connect to MySQL server`

**解决：**
1. 启动 MySQL 服务
2. 检查 .env 配置
3. 确认数据库已创建

---

## 📞 需要帮助？

如需我协助您完成以下任一事项，请告诉我：

1. ✅ **本地环境搭建** - 远程帮您配置
2. ✅ **服务器部署** - 完成阿里云部署
3. ✅ **功能演示** - 详细讲解每个模块
4. ✅ **数据初始化** - 创建测试数据
5. ✅ **问题排查** - 解决所有技术问题

---

**老板，请选择您想要的体验方式，我立即为您准备！** 🚀

- 方式 A：本地开发环境 - 双击 `start-dev.bat`
- 方式 B：生产环境部署 - SSH 执行部署脚本
- 方式 C：功能详细演示 - 我为您讲解每个模块
