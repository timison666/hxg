#!/bin/bash

# 棋牌室预约系统 - 阿里云生产环境部署脚本
# 服务器：182.92.187.104
# 域名：zzlm.gz.cn

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}棋牌室预约系统 - 生产环境部署${NC}"
echo -e "${GREEN}========================================${NC}"

# 配置变量
PROJECT_DIR="/var/www/chess-room"
DOMAIN="zzlm.gz.cn"
DB_NAME="chess_card_room"
DB_USER="chess_user"
DB_PASS="ChessRoom@2026!Secure"
ADMIN_EMAIL="admin@zzlm.gz.cn"

echo -e "${YELLOW}[1/12] 更新系统软件包...${NC}"
apt update
apt upgrade -y

echo -e "${YELLOW}[2/12] 安装必要工具...${NC}"
apt install -y git curl wget vim net-tools ufw fail2ban htop

echo -e "${YELLOW}[3/12] 安装 Python 和依赖...${NC}"
apt install -y python3-pip python3-venv python3-dev build-essential libmysqlclient-dev redis-server mysql-server

echo -e "${YELLOW}[4/12] 配置防火墙...${NC}"
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw allow 8000/tcp
echo "y" | ufw --force enable

echo -e "${YELLOW}[5/12] 启动 MySQL 和 Redis...${NC}"
systemctl start mysql
systemctl enable mysql
systemctl start redis
systemctl enable redis

echo -e "${YELLOW}[6/12] 创建数据库...${NC}"
mysql -u root << EOF
CREATE DATABASE IF NOT EXISTS ${DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASS}';
GRANT ALL PRIVILEGES ON ${DB_NAME}.* TO '${DB_USER}'@'localhost';
FLUSH PRIVILEGES;
EOF

echo -e "${YELLOW}[7/12] 克隆项目代码...${NC}"
mkdir -p ${PROJECT_DIR}
cd ${PROJECT_DIR}
git clone https://github.com/timison666/hxg.git .

echo -e "${YELLOW}[8/12] 配置 Python 虚拟环境...${NC}"
cd ${PROJECT_DIR}/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${YELLOW}[9/12] 配置环境变量...${NC}"
cat > .env << EOF
DEBUG=False
SECRET_KEY=\$(openssl rand -base64 32)
DB_NAME=${DB_NAME}
DB_USER=${DB_USER}
DB_PASSWORD=${DB_PASS}
DB_HOST=127.0.0.1
DB_PORT=3306
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
CORS_ALLOWED_ORIGINS=https://${DOMAIN},https://www.${DOMAIN}
MEDIA_ROOT=${PROJECT_DIR}/backend/media
STATIC_ROOT=${PROJECT_DIR}/backend/static
LOG_LEVEL=INFO
ALLOWED_HOSTS=${DOMAIN},www.${DOMAIN},182.92.187.104,localhost
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2
EOF

echo -e "${YELLOW}[10/12] 数据库迁移和初始化...${NC}"
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput

# 导入初始数据
if [ -f sql/init_data.sql ]; then
    mysql -u ${DB_USER} -p${DB_PASS} ${DB_NAME} < sql/init_data.sql
fi

# 创建超级管理员提示
echo ""
echo -e "${YELLOW}请设置超级管理员账号:${NC}"
python manage.py createsuperuser

echo -e "${YELLOW}[11/12] 创建 Systemd 服务...${NC}"

# Gunicorn 服务
cat > /etc/systemd/system/chess-room.service << EOF
[Unit]
Description=Gunicorn instance to serve chess room application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=${PROJECT_DIR}/backend
Environment="PATH=${PROJECT_DIR}/backend/venv/bin"
ExecStart=${PROJECT_DIR}/backend/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:8000 chess_card_room.wsgi:application

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Celery Worker 服务
cat > /etc/systemd/system/chess-room-celery.service << EOF
[Unit]
Description=Celery Worker Service for Chess Room
After=network.target redis.service mysql.service

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=${PROJECT_DIR}/backend
Environment="PATH=${PROJECT_DIR}/backend/venv/bin"
ExecStart=${PROJECT_DIR}/backend/venv/bin/celery -A chess_card_room worker --loglevel=info --detach

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Celery Beat 服务
cat > /etc/systemd/system/chess-room-beat.service << EOF
[Unit]
Description=Celery Beat Service for Chess Room
After=network.target redis.service mysql.service

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=${PROJECT_DIR}/backend
Environment="PATH=${PROJECT_DIR}/backend/venv/bin"
ExecStart=${PROJECT_DIR}/backend/venv/bin/celery -A chess_card_room beat --loglevel=info --detach

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 重新加载 systemd 并启动服务
systemctl daemon-reload
systemctl enable chess-room
systemctl start chess-room
systemctl enable chess-room-celery
systemctl start chess-room-celery
systemctl enable chess-room-beat
systemctl start chess-room-beat

echo -e "${YELLOW}[12/12] 配置 Nginx 和 SSL...${NC}"

# Nginx 配置
cat > /etc/nginx/sites-available/chess-room << EOF
server {
    listen 80;
    server_name ${DOMAIN} www.${DOMAIN};
    
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    
    location / {
        return 301 https://\$server_name\$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name ${DOMAIN} www.${DOMAIN};

    ssl_certificate /etc/letsencrypt/live/${DOMAIN}/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/${DOMAIN}/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;

    location /static/ {
        alias ${PROJECT_DIR}/backend/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias ${PROJECT_DIR}/backend/media/;
        expires 7d;
        add_header Cache-Control "public";
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        proxy_buffering off;
    }

    access_log /var/log/nginx/chess-room-access.log;
    error_log /var/log/nginx/chess-room-error.log;
}
EOF

# 启用站点
ln -s /etc/nginx/sites-available/chess-room /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# 创建 certbot 目录
mkdir -p /var/www/certbot

# 测试 Nginx 配置
nginx -t

# 重启 Nginx
systemctl restart nginx

# 申请 SSL 证书
echo -e "${YELLOW}正在申请 SSL 证书...${NC}"
apt install -y certbot python3-certbot-nginx
certbot --nginx -d ${DOMAIN} -d www.${DOMAIN} --non-interactive --agree-tos --email ${ADMIN_EMAIL}

# 重载 Nginx
systemctl reload nginx

# 设置文件权限
chown -R www-data:www-data ${PROJECT_DIR}/backend
chmod -R 755 ${PROJECT_DIR}/backend

# 创建日志文件
mkdir -p ${PROJECT_DIR}/backend/logs
touch ${PROJECT_DIR}/backend/logs/debug.log
chown www-data:www-data ${PROJECT_DIR}/backend/logs/debug.log

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ 部署完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "访问地址："
echo -e "  网站首页：${GREEN}https://${DOMAIN}${NC}"
echo -e "  管理后台：${GREEN}https://${DOMAIN}/admin/${NC}"
echo -e "  API 文档：${GREEN}https://${DOMAIN}/api/docs/${NC}"
echo ""
echo -e "服务状态："
echo -e "  Gunicorn: ${GREEN}运行中${NC}"
echo -e "  Celery Worker: ${GREEN}运行中${NC}"
echo -e "  Celery Beat: ${GREEN}运行中${NC}"
echo -e "  Nginx: ${GREEN}运行中${NC}"
echo ""
echo -e "查看日志："
echo -e "  tail -f ${PROJECT_DIR}/backend/logs/debug.log"
echo -e "  tail -f /var/log/nginx/chess-room-error.log"
echo -e "  journalctl -u chess-room -f"
echo ""
echo -e "${YELLOW}重要提示:${NC}"
echo -e "1. 请编辑 .env 文件配置微信小程序、支付宝、硬件设备密钥"
echo -e "2. 访问 https://${DOMAIN}/admin/ 修改默认密码"
echo -e "3. 定期备份数据库：mysqldump -u ${DB_USER} -p ${DB_NAME} > backup.sql"
echo ""
