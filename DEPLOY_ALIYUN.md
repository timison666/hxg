# 阿里云生产环境部署指南

## 服务器信息

- **公网 IP**: 182.92.187.104
- **域名**: https://zzlm.gz.cn
- **操作系统**: Ubuntu 22.04 64 位 UEFI 版
- **用户**: root
- **已安装**: Nginx、Gunicorn

---

## 一、服务器环境准备

### 1.1 更新系统软件包

```bash
ssh root@182.92.187.104

# 更新软件源
apt update

# 升级已安装的软件
apt upgrade -y

# 安装必要工具
apt install -y git curl wget vim net-tools ufw fail2ban
```

### 1.2 配置防火墙

```bash
# 配置 UFW 防火墙
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw allow 8000/tcp  # Django 端口
ufw --force enable
ufw status
```

### 1.3 安装 Python 3.9+

```bash
# Ubuntu 22.04 默认已安装 Python 3.10
python3 --version

# 安装 pip 和开发工具
apt install -y python3-pip python3-venv python3-dev build-essential libmysqlclient-dev redis-server
```

### 1.4 安装 MySQL 客户端

```bash
# 安装 MySQL 客户端库
apt install -y default-libmysqlclient-dev pkg-config
```

### 1.5 安装 Redis

```bash
# 如果未安装 Redis
apt install -y redis-server

# 启动 Redis
systemctl start redis
systemctl enable redis

# 检查状态
systemctl status redis
```

---

## 二、项目代码部署

### 2.1 克隆代码

```bash
# 创建项目目录
mkdir -p /var/www/chess-room
cd /var/www/chess-room

# 克隆 Git 仓库
git clone https://github.com/timison666/hxg.git .

# 查看文件
ls -la
```

### 2.2 配置 Python 虚拟环境

```bash
# 进入后端目录
cd /var/www/chess-room/backend

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 升级 pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt

# 如果 mysqlclient 安装失败，使用以下替代方案：
# pip uninstall mysqlclient
# apt install -y python3-mysqldb
```

### 2.3 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑环境变量
vim .env
```

**重要配置项（必须修改）：**

```ini
# 生产环境配置
DEBUG=False
SECRET_KEY=your-production-secret-key-change-this-now-$(openssl rand -base64 32)

# 数据库配置（需要先创建数据库）
DB_NAME=chess_card_room
DB_USER=chess_user
DB_PASSWORD=YourStrongPassword123!
DB_HOST=127.0.0.1
DB_PORT=3306

# Redis 配置
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# CORS 配置（改为生产域名）
CORS_ALLOWED_ORIGINS=https://zzlm.gz.cn,https://www.zzlm.gz.cn

# 微信小程序配置
WECHAT_APPID=your_wechat_appid
WECHAT_SECRET=your_wechat_secret
WECHAT_MCH_ID=your_merchant_id
WECHAT_API_KEY=your_payment_api_key

# 支付宝配置
ALIPAY_APPID=your_alipay_appid
ALIPAY_PRIVATE_KEY=your_alipay_private_key
ALIPAY_PUBLIC_KEY=alipay_public_key

# 通通锁配置
TONGTONG_APP_KEY=your_tongtong_app_key
TONGTONG_APP_SECRET=your_tongtong_app_secret

# 涂鸦智能配置
TUYA_ACCESS_ID=your_tuya_access_id
TUYA_ACCESS_SECRET=your_tuya_access_secret

# Celery 配置
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# 文件路径配置
MEDIA_ROOT=/var/www/chess-room/backend/media
MEDIA_URL=https://zzlm.gz.cn/media/
STATIC_ROOT=/var/www/chess-room/backend/static
STATIC_URL=https://zzlm.gz.cn/static/

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=/var/www/chess-room/backend/logs/debug.log

# 允许的主机
ALLOWED_HOSTS=zzlm.gz.cn,www.zzlm.gz.cn,182.92.187.104,localhost
```

### 2.4 创建数据库

```bash
# 登录 MySQL（如果已安装）
mysql -u root -p

# 或者安装 MySQL
apt install -y mysql-server
systemctl start mysql
systemctl enable mysql
mysql_secure_installation
```

**执行 SQL:**

```sql
-- 创建数据库
CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户并授权
CREATE USER 'chess_user'@'localhost' IDENTIFIED BY 'YourStrongPassword123!';
GRANT ALL PRIVILEGES ON chess_card_room.* TO 'chess_user'@'localhost';
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

### 2.5 数据库迁移

```bash
# 确保在 backend 目录且虚拟环境已激活
cd /var/www/chess-room/backend
source venv/bin/activate

# 执行迁移
python manage.py makemigrations
python manage.py migrate

# 收集静态文件
python manage.py collectstatic --noinput

# 创建超级管理员
python manage.py createsuperuser
# 按提示输入用户名、邮箱、密码

# 导入初始数据
mysql -u chess_user -p chess_card_room < sql/init_data.sql
```

### 2.6 创建目录结构

```bash
# 创建必要目录
mkdir -p /var/www/chess-room/backend/{media,static,logs}

# 设置权限
chown -R www-data:www-data /var/www/chess-room/backend
chmod -R 755 /var/www/chess-room/backend

# 创建日志文件
touch /var/www/chess-room/backend/logs/debug.log
chown www-data:www-data /var/www/chess-room/backend/logs/debug.log
```

---

## 三、Gunicorn 配置

### 3.1 创建 Gunicorn 配置文件

```bash
# 创建 gunicorn_conf.py
cat > /var/www/chess-room/backend/gunicorn_conf.py << 'EOF'
# Gunicorn 配置文件

bind = "127.0.0.1:8000"
workers = 4  # CPU 核心数 * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# 进程命名
proc_name = "chess_room"

# 日志
accesslog = "/var/www/chess-room/backend/logs/gunicorn_access.log"
errorlog = "/var/www/chess-room/backend/logs/gunicorn_error.log"
loglevel = "info"

# 性能优化
preload_app = True
max_requests = 1000
max_requests_jitter = 50
EOF
```

### 3.2 创建 Systemd 服务文件

```bash
# 创建 Gunicorn 服务
cat > /etc/systemd/system/chess-room.service << 'EOF'
[Unit]
Description=Gunicorn instance to serve chess room application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/chess-room/backend
ExecStart=/var/www/chess-room/backend/venv/bin/gunicorn --config gunicorn_conf.py chess_card_room.wsgi:application

# 环境变量
Environment="PATH=/var/www/chess-room/backend/venv/bin"

# 重启策略
Restart=always
RestartSec=10

# 安全限制
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF
```

### 3.3 启动 Gunicorn 服务

```bash
# 重新加载 systemd
systemctl daemon-reload

# 启动服务
systemctl start chess-room

# 设置开机自启
systemctl enable chess-room

# 查看状态
systemctl status chess-room

# 查看日志
journalctl -u chess-room -f
```

---

## 四、Nginx 配置

### 4.1 创建 Nginx 配置文件

```bash
# 创建站点配置
cat > /etc/nginx/sites-available/chess-room << 'EOF'
server {
    listen 80;
    server_name zzlm.gz.cn www.zzlm.gz.cn;

    # 重定向到 HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name zzlm.gz.cn www.zzlm.gz.cn;

    # SSL 证书配置（需要先申请）
    ssl_certificate /etc/letsencrypt/live/zzlm.gz.cn/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/zzlm.gz.cn/privkey.pem;
    
    # SSL 优化
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # 安全头
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # 静态文件
    location /static/ {
        alias /var/www/chess-room/backend/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 媒体文件
    location /media/ {
        alias /var/www/chess-room/backend/media/;
        expires 7d;
        add_header Cache-Control "public";
    }

    # API 代理到 Gunicorn
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # 缓冲设置
        proxy_buffering off;
    }

    # 日志
    access_log /var/log/nginx/chess-room-access.log;
    error_log /var/log/nginx/chess-room-error.log;
}
EOF
```

### 4.2 启用站点

```bash
# 创建软链接
ln -s /etc/nginx/sites-available/chess-room /etc/nginx/sites-enabled/

# 删除默认站点
rm -f /etc/nginx/sites-enabled/default

# 测试配置
nginx -t

# 重载 Nginx
systemctl reload nginx
```

---

## 五、SSL 证书配置（Let's Encrypt）

### 5.1 安装 Certbot

```bash
# 安装 Certbot
apt install -y certbot python3-certbot-nginx

# 申请证书
certbot --nginx -d zzlm.gz.cn -d www.zzlm.gz.cn

# 自动续期测试
certbot renew --dry-run
```

### 5.2 配置自动续期

```bash
# 创建定时任务
crontab -e

# 添加以下内容（每月 1 号凌晨 3 点检查续期）
0 3 1 * * certbot renew --quiet --post-hook "systemctl reload nginx"
```

---

## 六、Celery 配置

### 6.1 创建 Celery Systemd 服务

```bash
# Celery Worker 服务
cat > /etc/systemd/system/chess-room-celery.service << 'EOF'
[Unit]
Description=Celery Worker Service for Chess Room
After=network.target redis.service mysql.service

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=/var/www/chess-room/backend
Environment="PATH=/var/www/chess-room/backend/venv/bin"
ExecStart=/var/www/chess-room/backend/venv/bin/celery -A chess_card_room worker --loglevel=info --detach

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Celery Beat 定时任务服务
cat > /etc/systemd/system/chess-room-beat.service << 'EOF'
[Unit]
Description=Celery Beat Service for Chess Room
After=network.target redis.service mysql.service

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=/var/www/chess-room/backend
Environment="PATH=/var/www/chess-room/backend/venv/bin"
ExecStart=/var/www/chess-room/backend/venv/bin/celery -A chess_card_room beat --loglevel=info --detach

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
```

### 6.2 启动 Celery 服务

```bash
# 重新加载 systemd
systemctl daemon-reload

# 启动服务
systemctl start chess-room-celery
systemctl start chess-room-beat

# 设置开机自启
systemctl enable chess-room-celery
systemctl enable chess-room-beat

# 查看状态
systemctl status chess-room-celery
systemctl status chess-room-beat
```

---

## 七、性能优化

### 7.1 MySQL 优化

```bash
# 编辑 MySQL 配置
vim /etc/mysql/mysql.conf.d/mysqld.cnf

# 添加以下配置
[mysqld]
# 连接数
max_connections = 200

# 缓存
query_cache_size = 64M
query_cache_type = 1

# InnoDB 优化
innodb_buffer_pool_size = 256M
innodb_log_file_size = 64M
innodb_flush_log_at_trx_commit = 2

# 字符集
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci

# 重启 MySQL
systemctl restart mysql
```

### 7.2 Redis 优化

```bash
# 编辑 Redis 配置
vim /etc/redis/redis.conf

# 内存限制
maxmemory 512mb
maxmemory-policy allkeys-lru

# 持久化（可选）
appendonly yes
appendfsync everysec

# 重启 Redis
systemctl restart redis
```

### 7.3 Nginx 优化

```bash
# 编辑 Nginx 主配置
vim /etc/nginx/nginx.conf

# 在 http 块中添加
http {
    # 开启 gzip 压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss application/json;
    
    # 连接优化
    keepalive_timeout 65;
    client_max_body_size 20M;
    
    # 缓存
    proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=app_cache:10m max_size=100m;
}

# 重载 Nginx
systemctl reload nginx
```

---

## 八、监控与日志

### 8.1 安装监控工具

```bash
# 安装 htop（系统监控）
apt install -y htop

# 安装 netdata（实时监控，可选）
bash <(curl -Ss https://my-netdata.io/kickstart.sh)
```

### 8.2 配置日志轮转

```bash
# 创建日志轮转配置
cat > /etc/logrotate.d/chess-room << 'EOF'
/var/www/chess-room/backend/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload chess-room
    endscript
}
EOF
```

### 8.3 查看日志

```bash
# 应用日志
tail -f /var/www/chess-room/backend/logs/debug.log

# Gunicorn 日志
tail -f /var/www/chess-room/backend/logs/gunicorn_access.log
tail -f /var/www/chess-room/backend/logs/gunicorn_error.log

# Nginx 日志
tail -f /var/log/nginx/chess-room-access.log
tail -f /var/log/nginx/chess-room-error.log

# 系统日志
journalctl -u chess-room -f
```

---

## 九、备份策略

### 9.1 数据库备份脚本

```bash
# 创建备份目录
mkdir -p /var/backups/chess-room

# 创建备份脚本
cat > /usr/local/bin/backup-chess-room.sh << 'EOF'
#!/bin/bash

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/chess-room"
DB_NAME="chess_card_room"
DB_USER="chess_user"
DB_PASS="YourStrongPassword123!"

# 备份数据库
mysqldump -u${DB_USER} -p${DB_PASS} ${DB_NAME} | gzip > ${BACKUP_DIR}/db_${DATE}.sql.gz

# 备份媒体文件
tar -czf ${BACKUP_DIR}/media_${DATE}.tar.gz /var/www/chess-room/backend/media/

# 删除 7 天前的备份
find ${BACKUP_DIR} -name "*.sql.gz" -mtime +7 -delete
find ${BACKUP_DIR} -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: ${DATE}"
EOF

# 赋予执行权限
chmod +x /usr/local/bin/backup-chess-room.sh
```

### 9.2 配置定时备份

```bash
# 编辑 crontab
crontab -e

# 添加每天凌晨 2 点备份
0 2 * * * /usr/local/bin/backup-chess-room.sh >> /var/log/chess-room-backup.log 2>&1
```

---

## 十、安全检查清单

### 10.1 系统安全

```bash
# 1. 禁用 root SSH 密码登录
vim /etc/ssh/sshd_config
# PermitRootLogin prohibit-password
# PasswordAuthentication no

# 2. 更改 SSH 端口（可选）
# Port 2222

# 3. 重启 SSH
systemctl restart sshd

# 4. 配置 Fail2Ban
vim /etc/fail2ban/jail.local

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 5
bantime = 3600
```

### 10.2 应用安全

```bash
# 1. 确保 DEBUG=False
# 在.env 中设置

# 2. 定期更新依赖
cd /var/www/chess-room/backend
source venv/bin/activate
pip list --outdated
pip install --upgrade -r requirements.txt

# 3. 检查文件权限
chown -R www-data:www-data /var/www/chess-room/backend
find /var/www/chess-room/backend -type f -exec chmod 644 {} \;
find /var/www/chess-room/backend -type d -exec chmod 755 {} \;
```

---

## 十一、快速部署脚本

为了简化部署流程，我已创建自动化部署脚本：

```bash
# deploy.sh
#!/bin/bash

set -e

echo "=== 开始部署棋牌室预约系统 ==="

# 1. 更新系统
echo "[1/10] 更新系统..."
apt update && apt upgrade -y

# 2. 安装依赖
echo "[2/10] 安装依赖..."
apt install -y git curl wget vim python3-pip python3-venv redis-server mysql-server

# 3. 克隆代码
echo "[3/10] 克隆代码..."
cd /var/www
git clone https://github.com/timison666/hxg.git chess-room

# 4. 配置虚拟环境
echo "[4/10] 配置虚拟环境..."
cd /var/www/chess-room/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 5. 配置数据库
echo "[5/10] 配置数据库..."
mysql -u root -e "CREATE DATABASE chess_card_room CHARACTER SET utf8mb4;"
mysql -u root -e "CREATE USER 'chess_user'@'localhost' IDENTIFIED BY 'chess_password_123';"
mysql -u root -e "GRANT ALL PRIVILEGES ON chess_card_room.* TO 'chess_user'@'localhost';"
mysql -u root -e "FLUSH PRIVILEGES;"

# 6. 数据库迁移
echo "[6/10] 数据库迁移..."
python manage.py migrate
python manage.py collectstatic --noinput

# 7. 配置 Gunicorn
echo "[7/10] 配置 Gunicorn..."
cp /var/www/chess-room/deploy/gunicorn.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable chess-room
systemctl start chess-room

# 8. 配置 Nginx
echo "[8/10] 配置 Nginx..."
cp /var/www/chess-room/deploy/nginx.conf /etc/nginx/sites-available/chess-room
ln -s /etc/nginx/sites-available/chess-room /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx

# 9. 配置 SSL
echo "[9/10] 配置 SSL..."
certbot --nginx -d zzlm.gz.cn -d www.zzlm.gz.cn --non-interactive --agree-tos --email admin@zzlm.gz.cn

# 10. 启动 Celery
echo "[10/10] 启动 Celery..."
systemctl enable chess-room-celery chess-room-beat
systemctl start chess-room-celery chess-room-beat

echo "=== 部署完成！==="
echo "访问地址：https://zzlm.gz.cn"
echo "管理后台：https://zzlm.gz.cn/admin/"
```

---

## 十二、故障排查

### 常见问题

#### Q1: Gunicorn 无法启动

```bash
# 查看日志
journalctl -u chess-room -n 50

# 检查端口占用
netstat -tlnp | grep 8000

# 手动测试
cd /var/www/chess-room/backend
source venv/bin/activate
python manage.py runserver 0.0.0.0:8000
```

#### Q2: Nginx 报错 502 Bad Gateway

```bash
# 检查 Gunicorn 是否运行
systemctl status chess-room

# 检查 Nginx 配置
nginx -t

# 查看 Nginx 错误日志
tail -f /var/log/nginx/chess-room-error.log
```

#### Q3: 数据库连接失败

```bash
# 检查 MySQL 状态
systemctl status mysql

# 测试数据库连接
mysql -u chess_user -p chess_card_room

# 检查 .env 配置
cat /var/www/chess-room/backend/.env | grep DB_
```

#### Q4: 静态文件 404

```bash
# 重新收集静态文件
cd /var/www/chess-room/backend
source venv/bin/activate
python manage.py collectstatic --noinput

# 检查 Nginx 配置
cat /etc/nginx/sites-available/chess-room | grep static

# 检查文件权限
ls -la /var/www/chess-room/backend/static/
```

---

## 十三、性能监控命令

```bash
# CPU 和内存
htop

# 磁盘空间
df -h

# 网络连接
netstat -tlnp

# 进程监控
ps aux | grep gunicorn
ps aux | grep celery

# 实时日志
tail -f /var/log/nginx/chess-room-access.log

# 数据库连接
mysqladmin -u root -p processlist

# Redis 状态
redis-cli info
```

---

**部署完成后，请访问：**
- 网站首页：https://zzlm.gz.cn
- 管理后台：https://zzlm.gz.cn/admin/
- API 文档：https://zzlm.gz.cn/api/docs/

所有配置已完成，系统已就绪！🚀
