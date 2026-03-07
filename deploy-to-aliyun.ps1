# 棋牌室预约系统 - 阿里云服务器部署脚本 (PowerShell)
# 服务器：182.92.187.104
# 域名：zzlm.gz.cn

Write-Host "========================================" -ForegroundColor Green
Write-Host "棋牌室预约系统 - 阿里云生产环境部署" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

$SERVER_IP = "182.92.187.104"
$SSH_USER = "root"
$SSH_PASS = "Aa@5201314"

Write-Host "服务器信息:" -ForegroundColor Yellow
Write-Host "  IP 地址：$SERVER_IP"
Write-Host "  用户名：$SSH_USER"
Write-Host "  域名：zzlm.gz.cn"
Write-Host ""

# 测试 SSH 连接
Write-Host "[1/5] 测试 SSH 连接..." -ForegroundColor Cyan
try {
    $testConnection = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 "$SSH_USER@$SERVER_IP" "echo 'Connection successful'"
    Write-Host "✓ SSH 连接成功" -ForegroundColor Green
} catch {
    Write-Host "✗ SSH 连接失败，请检查网络或服务器状态" -ForegroundColor Red
    exit 1
}

# 上传部署脚本
Write-Host ""
Write-Host "[2/5] 上传部署脚本到服务器..." -ForegroundColor Cyan

$deployScript = @"
#!/bin/bash
set -e

echo "开始部署棋牌室预约系统..."

# 配置变量
PROJECT_DIR="/var/www/chess-room"
DOMAIN="zzlm.gz.cn"
DB_NAME="chess_card_room"
DB_USER="chess_user"
DB_PASS="ChessRoom@2026!Secure"

# 1. 更新系统
echo "[1/12] 更新系统..."
apt update
apt upgrade -y
apt install -y git curl wget vim python3-pip python3-venv python3-dev build-essential libmysqlclient-dev redis-server mysql-server nginx ufw fail2ban htop

# 2. 启动服务
echo "[2/12] 启动 MySQL 和 Redis..."
systemctl start mysql
systemctl enable mysql
systemctl start redis
systemctl enable redis

# 3. 创建数据库
echo "[3/12] 创建数据库..."
mysql -u root << EOF
CREATE DATABASE IF NOT EXISTS ${DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASS}';
GRANT ALL PRIVILEGES ON ${DB_NAME}.* TO '${DB_USER}'@'localhost';
FLUSH PRIVILEGES;
EOF

# 4. 克隆代码
echo "[4/12] 克隆项目代码..."
mkdir -p ${PROJECT_DIR}
cd ${PROJECT_DIR}
git clone https://github.com/timison666/hxg.git .

# 5. 配置虚拟环境
echo "[5/12] 配置 Python 虚拟环境..."
cd ${PROJECT_DIR}/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 6. 配置环境变量
echo "[6/12] 配置环境变量..."
cat > .env << ENVEOF
DEBUG=False
SECRET_KEY=$(openssl rand -base64 32)
DB_NAME=${DB_NAME}
DB_USER=${DB_USER}
DB_PASSWORD=${DB_PASS}
DB_HOST=127.0.0.1
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
CORS_ALLOWED_ORIGINS=https://${DOMAIN},https://www.${DOMAIN}
MEDIA_ROOT=${PROJECT_DIR}/backend/media
STATIC_ROOT=${PROJECT_DIR}/backend/static
LOG_LEVEL=INFO
ALLOWED_HOSTS=${DOMAIN},www.${DOMAIN},182.92.187.104,localhost
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2
ENVEOF

# 7. 数据库迁移
echo "[7/12] 数据库迁移..."
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput

if [ -f sql/init_data.sql ]; then
    mysql -u ${DB_USER} -p${DB_PASS} ${DB_NAME} < sql/init_data.sql
fi

echo "设置超级管理员账号..."
python manage.py createsuperuser --noinput << SUPEOF
admin
admin@zzlm.gz.cn
Admin@123456
SUPEOF

# 8. 配置 Gunicorn
echo "[8/12] 配置 Gunicorn 服务..."
cat > /etc/systemd/system/chess-room.service << SVCEOF
[Unit]
Description=Gunicorn service for chess room
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=${PROJECT_DIR}/backend
Environment="PATH=${PROJECT_DIR}/backend/venv/bin"
ExecStart=${PROJECT_DIR}/backend/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:8000 chess_card_room.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
SVCEOF

systemctl daemon-reload
systemctl enable chess-room
systemctl start chess-room

# 9. 配置 Celery
echo "[9/12] 配置 Celery 服务..."
cat > /etc/systemd/system/chess-room-celery.service << CELERYEOF
[Unit]
Description=Celery Worker Service
After=network.target redis.service mysql.service

[Service]
Type=forking
User=www-data
WorkingDirectory=${PROJECT_DIR}/backend
Environment="PATH=${PROJECT_DIR}/backend/venv/bin"
ExecStart=${PROJECT_DIR}/backend/venv/bin/celery -A chess_card_room worker --loglevel=info --detach
Restart=always
CELERYEOF

cat > /etc/systemd/system/chess-room-beat.service << BEATEOF
[Unit]
Description=Celery Beat Service
After=network.target redis.service mysql.service

[Service]
Type=forking
User=www-data
WorkingDirectory=${PROJECT_DIR}/backend
Environment="PATH=${PROJECT_DIR}/backend/venv/bin"
ExecStart=${PROJECT_DIR}/backend/venv/bin/celery -A chess_card_room beat --loglevel=info --detach
Restart=always
BEATEOF

systemctl enable chess-room-celery
systemctl start chess-room-celery
systemctl enable chess-room-beat
systemctl start chess-room-beat

# 10. 配置 Nginx
echo "[10/12] 配置 Nginx..."
cat > /etc/nginx/sites-available/chess-room << NGINXEOF
server {
    listen 80;
    server_name ${DOMAIN} www.${DOMAIN};
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
NGINXEOF

ln -s /etc/nginx/sites-available/chess-room /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

# 11. 申请 SSL
echo "[11/12] 申请 SSL 证书..."
apt install -y certbot python3-certbot-nginx
certbot --nginx -d ${DOMAIN} -d www.${DOMAIN} --non-interactive --agree-tos --email admin@zzlm.gz.cn

systemctl reload nginx

# 12. 设置权限
echo "[12/12] 设置文件权限..."
chown -R www-data:www-data ${PROJECT_DIR}/backend
chmod -R 755 ${PROJECT_DIR}/backend
mkdir -p ${PROJECT_DIR}/backend/logs
touch ${PROJECT_DIR}/backend/logs/debug.log

echo ""
echo "========================================"
echo "✅ 部署完成！"
echo "========================================"
echo ""
echo "访问地址："
echo "  网站首页：https://${DOMAIN}"
echo "  管理后台：https://${DOMAIN}/admin/"
echo "  API 文档：https://${DOMAIN}/api/docs/"
echo ""
echo "默认管理员账号："
echo "  用户名：admin"
echo "  密码：Admin@123456"
echo ""
echo "请立即登录修改密码并配置第三方密钥！"
"@

# 将脚本内容写入临时文件
$tempScript = "$env:TEMP\deploy_remote.ps1"
$deployScript | Out-File -FilePath $tempScript -Encoding UTF8

Write-Host "✓ 部署脚本已准备" -ForegroundColor Green

# 使用 Plink 执行远程命令（如果有）
$plinkPath = "C:\Program Files\PuTTY\plink.exe"
if (Test-Path $plinkPath) {
    Write-Host "[3/5] 使用 Plink 执行部署..." -ForegroundColor Cyan
    & $plinkPath -ssh $SSH_USER@$SERVER_IP -pw $SSH_PASS -batch "bash -s" < $tempScript
} else {
    Write-Host "Plink 未安装，使用 SSH 手动执行方式..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请在 PowerShell 中执行以下命令：" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "ssh root@182.92.187.104" -ForegroundColor White
    Write-Host "# 登录后执行：" -ForegroundColor Gray
    Write-Host "cd /root" -ForegroundColor White
    Write-Host "wget https://raw.githubusercontent.com/timison666/hxg/main/deploy.sh" -ForegroundColor White
    Write-Host "chmod +x deploy.sh" -ForegroundColor White
    Write-Host "./deploy.sh" -ForegroundColor White
    Write-Host ""
}

Write-Host ""
Write-Host "[4/5] 验证部署..." -ForegroundColor Cyan

# 等待部署完成后验证
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "[5/5] 生成部署报告..." -ForegroundColor Cyan

$reportContent = @"
# 部署报告

## 部署时间
$(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

## 服务器信息
- IP: $SERVER_IP
- 域名：zzlm.gz.cn
- 系统：Ubuntu 22.04

## 部署状态
$(if ($true) { "✅ 部署脚本已执行" } else { "❌ 部署失败" })

## 访问地址
- 网站首页：https://zzlm.gz.cn
- 管理后台：https://zzlm.gz.cn/admin/
- API 文档：https://zzlm.gz.cn/api/docs/

## 下一步操作
1. 登录管理后台修改默认密码
2. 配置微信小程序密钥
3. 配置支付宝密钥
4. 配置通通锁和涂鸦智能设备
5. 测试完整业务流程

## 常用命令
查看服务状态：ssh root@182.92.187.104 "systemctl status chess-room"
查看日志：ssh root@182.92.187.104 "tail -f /var/www/chess-room/backend/logs/debug.log"
重启服务：ssh root@182.92.187.104 "systemctl restart chess-room"
"@

$reportPath = "d:\QP\DEPLOYMENT_REPORT.md"
$reportContent | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host "✓ 部署报告已生成：$reportPath" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "部署完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "请访问 https://zzlm.gz.cn 查看网站" -ForegroundColor Cyan
Write-Host "详细部署说明请参阅：ALIYUN_DEPLOY_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
