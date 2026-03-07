# 项目快速开始指南

## 重要提示

本项目已创建基础架构，但需要安装依赖和配置环境才能运行。请按照以下步骤操作：

## 第一步：安装必需软件

### Windows 系统

1. **Python 3.9+**
   - 下载地址：https://www.python.org/downloads/
   - 安装时勾选 "Add Python to PATH"

2. **Node.js 18+**
   - 下载地址：https://nodejs.org/
   - 选择 LTS 版本

3. **MySQL 8.0+**
   - 下载地址：https://dev.mysql.com/downloads/installer/
   - 选择 MySQL Installer for Windows

4. **Redis（Windows 版）**
   - 下载地址：https://github.com/microsoftarchive/redis/releases
   - 下载 Redis-x64-3.0.504.msi

5. **微信开发者工具**
   - 下载地址：https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html

## 第二步：后端服务配置（必须）

### 1. 安装 Python 依赖

打开 PowerShell 或 CMD，执行：

```powershell
cd d:\QP\backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 升级 pip
python -m pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

如果遇到错误 `mysqlclient` 安装失败：
```powershell
# 方式 1: 使用预编译的 wheel 文件
pip install https://download.lfd.uci.edu/pythonlibs/w4tpyw3w/mysqlclient-2.2.0-cp39-cp39-win_amd64.whl

# 方式 2: 使用 pymysql 替代（修改 settings.py）
pip install pymysql
```

### 2. 配置数据库

```sql
-- 登录 MySQL
mysql -u root -p

-- 创建数据库
CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户（可选）
CREATE USER 'chess_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON chess_card_room.* TO 'chess_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. 配置环境变量

复制 `d:\QP\backend\.env.example` 为 `d:\QP\backend\.env`

编辑 `.env` 文件，至少配置

```ini
DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

DB_NAME=chess_card_room
DB_USER=root
DB_PASSWORD=你的 MySQL 密码

REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

### 4. 初始化数据库

```powershell
# 确保在 backend 目录且虚拟环境已激活
python manage.py makemigrations
python manage.py migrate

# 创建超级管理员（按提示输入用户名和密码）
python manage.py createsuperuser
```

### 5. 启动后端服务

```powershell
# 终端 1: 启动 Django
python manage.py runserver 0.0.0.0:8000

# 终端 2: 启动 Celery Worker（可选，定时任务需要）
celery -A chess_card_room worker -l info

# 终端 3: 启动 Celery Beat（可选）
celery -A chess_card_room beat -l info
```

访问 http://localhost:8000/admin 测试是否成功

## 第三步：管理端 Web 配置（可选）

```powershell
cd d:\QP\admin

# 安装依赖
npm install

# 如果 npm install 失败，尝试使用淘宝镜像
npm config set registry https://registry.npmmirror.com
npm install

# 启动开发服务器
npm run dev

# 访问 http://localhost:5173
```

注意：首次运行需要先创建登录页面和 API 接口。

## 第四步：用户端小程序配置（可选）

```powershell
cd d:\QP\miniprogram

# 安装依赖
npm install

# 使用 HBuilderX 打开项目
# 或使用命令行（需要安装 uni-app CLI）
```

## 常见问题解决

### 1. pip 安装依赖失败

```powershell
# 使用淘宝镜像
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 重新安装
pip install -r requirements.txt
```

### 2. MySQL 连接失败

检查 MySQL 服务是否运行：
```powershell
# Windows
services.msc
# 找到 MySQL 服务，右键启动
```

### 3. Redis 连接失败

检查 Redis 服务是否运行：
```powershell
# 如果安装了 Redis 服务
redis-cli ping
# 应该返回 PONG
```

### 4. Django 迁移错误

```powershell
# 清除迁移缓存
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete

# 重新迁移
python manage.py makemigrations
python manage.py migrate
```

## 下一步开发计划

当前已完成项目基础架构搭建，接下来需要：

1. ✅ **阶段一完成**: 项目初始化 ✓
2. ⏳ **阶段二**: 实现所有 Django Models（用户、包间、订单、设备等）
3. ⏳ **阶段三**: 硬件对接（通通锁、涂鸦智能）
4. ⏳ **阶段四**: 管理端功能开发
5. ⏳ **阶段五**: 用户端小程序开发
6. ⏳ **阶段六**: 支付对接
7. ⏳ **阶段七**: 系统集成测试
8. ⏳ **阶段八**: 部署上线

## 技术支持

如遇到问题，请查看：
- 主文档：`d:\QP\README.md`
- 后端文档：`d:\QP\backend\README.md`

---

**当前进度**: 阶段一（项目初始化）已完成  
**下一步**: 继续实现阶段二（数据库模型开发）
