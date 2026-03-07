# 阿里云服务器快速部署指南

## 服务器信息

- **公网 IP**: 182.92.187.104
- **域名**: zzlm.gz.cn
- **系统**: Ubuntu 22.04 64 位
- **用户**: root

---

## 方法一：一键自动部署（推荐）

### 步骤 1: SSH 登录服务器

在 Windows PowerShell 中执行：

```powershell
ssh root@182.92.187.104
# 输入密码：Aa@5201314
```

首次连接会提示确认指纹，输入 `yes`

### 步骤 2: 上传部署脚本

登录后，在服务器上执行：

```bash
# 下载部署脚本
cd /root
wget https://raw.githubusercontent.com/timison666/hxg/main/deploy.sh

# 或者使用 curl
curl -O https://raw.githubusercontent.com/timison666/hxg/main/deploy.sh

# 赋予执行权限
chmod +x deploy.sh
```

### 步骤 3: 执行自动部署

```bash
./deploy.sh
```

**脚本会自动完成以下操作：**
1. ✅ 更新系统和安装依赖
2. ✅ 配置防火墙
3. ✅ 安装 MySQL 和 Redis
4. ✅ 创建数据库和用户
5. ✅ 克隆项目代码
6. ✅ 配置 Python 虚拟环境
7. ✅ 安装 Python 依赖
8. ✅ 配置环境变量
9. ✅ 数据库迁移
10. ✅ 创建超级管理员账号
11. ✅ 配置 Gunicorn、Celery 服务
12. ✅ 配置 Nginx 和 SSL 证书

### 步骤 4: 配置密钥

部署完成后，编辑 `.env` 文件：

```bash
vim /var/www/chess-room/backend/.env
```

**必须配置的密钥：**

```ini
# 微信小程序
WECHAT_APPID=你的小程序 AppID
WECHAT_SECRET=你的小程序 Secret
WECHAT_MCH_ID=你的商户号
WECHAT_API_KEY=你的支付 API Key

# 支付宝
ALIPAY_APPID=你的应用 ID
ALIPAY_PRIVATE_KEY=你的私钥
ALIPAY_PUBLIC_KEY=支付宝公钥

# 通通锁
TONGTONG_APP_KEY=你的 AppKey
TONGTONG_APP_SECRET=你的 AppSecret

# 涂鸦智能
TUYA_ACCESS_ID=你的 Access ID
TUYA_ACCESS_SECRET=你的 Access Secret
```

保存后重启服务：

```bash
systemctl restart chess-room
systemctl restart chess-room-celery
systemctl restart chess-room-beat
```

---

## 方法二：手动分步部署

如果自动脚本失败，可以手动执行以下步骤：

### 1. 更新系统

```bash
apt update && apt upgrade -y
```

### 2. 安装必要软件

```bash
apt install -y git curl wget vim python3-pip python3-venv \
    python3-dev build-essential libmysqlclient-dev redis-server mysql-server \
    nginx supervisor
```

### 3. 启动服务

```bash
systemctl start mysql
systemctl enable mysql
systemctl start redis
systemctl enable redis
```

### 4. 创建数据库

```bash
mysql -u root << EOF
CREATE DATABASE chess_card_room CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'chess_user'@'localhost' IDENTIFIED BY 'ChessRoom@2026!Secure';
GRANT ALL PRIVILEGES ON chess_card_room.* TO 'chess_user'@'localhost';
FLUSH PRIVILEGES;
EOF
```

### 5. 克隆代码

```bash
mkdir -p /var/www/chess-room
cd /var/www/chess-room
git clone https://github.com/timison666/hxg.git .
```

### 6. 配置虚拟环境

```bash
cd /var/www/chess-room/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 7. 配置环境变量

```bash
cat > .env << 'EOF'
DEBUG=False
SECRET_KEY=your-secret-key-change-this
DB_NAME=chess_card_room
DB_USER=chess_user
DB_PASSWORD=ChessRoom@2026!Secure
DB_HOST=127.0.0.1
REDIS_HOST=127.0.0.1
CORS_ALLOWED_ORIGINS=https://zzlm.gz.cn
ALLOWED_HOSTS=zzlm.gz.cn,www.zzlm.gz.cn,182.92.187.104
EOF
```

### 8. 数据库迁移

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### 9. 配置 Gunicorn

```bash
cat > /etc/systemd/system/chess-room.service << 'EOF'
[Unit]
Description=Gunicorn service for chess room
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/chess-room/backend
ExecStart=/var/www/chess-room/backend/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:8000 chess_card_room.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable chess-room
systemctl start chess-room
```

### 10. 配置 Nginx

```bash
cat > /etc/nginx/sites-available/chess-room << 'EOF'
server {
    listen 80;
    server_name zzlm.gz.cn www.zzlm.gz.cn;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

ln -s /etc/nginx/sites-available/chess-room /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx
```

### 11. 申请 SSL 证书

```bash
apt install -y certbot python3-certbot-nginx
certbot --nginx -d zzlm.gz.cn -d www.zzlm.gz.cn
```

---

## 验证部署

### 检查服务状态

```bash
# 检查 Gunicorn
systemctl status chess-room

# 检查 Nginx
systemctl status nginx

# 检查 MySQL
systemctl status mysql

# 检查 Redis
systemctl status redis

# 检查 Celery
systemctl status chess-room-celery
systemctl status chess-room-beat
```

### 查看日志

```bash
# Gunicorn 日志
journalctl -u chess-room -f

# Nginx 错误日志
tail -f /var/log/nginx/chess-room-error.log

# 应用日志
tail -f /var/www/chess-room/backend/logs/debug.log
```

### 测试访问

```bash
# 本地测试
curl http://127.0.0.1:8000/api/

# 远程测试
curl https://zzlm.gz.cn/api/
```

---

## 常用运维命令

### 重启服务

```bash
# 重启 Gunicorn
systemctl restart chess-room

# 重启 Celery
systemctl restart chess-room-celery
systemctl restart chess-room-beat

# 重启 Nginx
systemctl restart nginx

# 重启 MySQL
systemctl restart mysql

# 重启 Redis
systemctl restart redis
```

### 查看日志

```bash
# 实时日志
tail -f /var/www/chess-room/backend/logs/debug.log
tail -f /var/log/nginx/chess-room-error.log
journalctl -u chess-room -f

# 最近 100 行
tail -n 100 /var/www/chess-room/backend/logs/debug.log
```

### 数据库备份

```bash
# 备份数据库
mysqldump -u chess_user -pChessRoom@2026!Secure chess_card_room > backup_$(date +%Y%m%d).sql

# 恢复数据库
mysql -u chess_user -pChessRoom@2026!Secure chess_card_room < backup.sql
```

### 更新代码

```bash
cd /var/www/chess-room
git pull origin main
source backend/venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
systemctl restart chess-room
```

---

## 故障排查

### 问题 1: 502 Bad Gateway

**原因**: Gunicorn 未运行或崩溃

**解决**:
```bash
systemctl status chess-room
journalctl -u chess-room -n 50
systemctl restart chess-room
```

### 问题 2: 数据库连接失败

**原因**: MySQL 未运行或密码错误

**解决**:
```bash
systemctl status mysql
mysql -u chess_user -p -e "SELECT 1"
cat /var/www/chess-room/backend/.env | grep DB_
```

### 问题 3: 静态文件 404

**原因**: 静态文件未收集或路径错误

**解决**:
```bash
cd /var/www/chess-room/backend
source venv/bin/activate
python manage.py collectstatic --noinput
ls -la /var/www/chess-room/backend/static/
```

### 问题 4: 端口被占用

**原因**: 8000 端口已被其他程序使用

**解决**:
```bash
netstat -tlnp | grep 8000
kill -9 <PID>
systemctl restart chess-room
```

---

## 安全建议

### 1. 修改默认密码

立即修改超级管理员密码：
```bash
https://zzlm.gz.cn/admin/
```

### 2. 配置防火墙

```bash
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw allow 8000/tcp
ufw --force enable
```

### 3. 禁用 root SSH 登录

```bash
vim /etc/ssh/sshd_config
# 修改：PermitRootLogin no
# PasswordAuthentication no
systemctl restart sshd
```

### 4. 定期更新

```bash
# 系统更新
apt update && apt upgrade -y

# 依赖更新
cd /var/www/chess-room/backend
source venv/bin/activate
pip list --outdated
pip install --upgrade -r requirements.txt
```

### 5. 监控日志

```bash
# 安装日志监控工具
apt install -y lnav

# 监控多个日志文件
lnav /var/log/nginx/*.log /var/www/chess-room/backend/logs/*.log
```

---

## 性能优化

### 1. 调整 Gunicorn Worker 数量

```bash
# 编辑 systemd 服务
vim /etc/systemd/system/chess-room.service

# 修改 workers 数量（CPU 核心数 * 2 + 1）
ExecStart=/var/www/chess-room/backend/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:8000 chess_card_room.wsgi:application
```

### 2. 优化 MySQL

```bash
vim /etc/mysql/mysql.conf.d/mysqld.cnf

# 添加配置
[mysqld]
max_connections = 200
query_cache_size = 64M
innodb_buffer_pool_size = 256M
```

### 3. 优化 Redis

```bash
vim /etc/redis/redis.conf

# 添加配置
maxmemory 512mb
maxmemory-policy allkeys-lru
```

### 4. 启用 Nginx 缓存

```bash
vim /etc/nginx/nginx.conf

# 在 http 块中添加
http {
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript;
    
    proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=app_cache:10m;
}
```

---

## 监控告警

### 安装 Netdata 实时监控

```bash
bash <(curl -Ss https://my-netdata.io/kickstart.sh)
```

安装后访问：`http://182.92.187.104:19999`

### 配置邮件告警

```bash
apt install -y ssmtp

# 配置邮件服务器
vim /etc/ssmtp/ssmtp.conf
```

---

## 快速参考卡片

```bash
# 服务管理
systemctl {start|stop|restart|status} chess-room
systemctl {start|stop|restart|status} nginx
systemctl {start|stop|restart|status} mysql
systemctl {start|stop|restart|status} redis

# 日志查看
tail -f /var/www/chess-room/backend/logs/debug.log
journalctl -u chess-room -f
tail -f /var/log/nginx/error.log

# 数据库操作
mysql -u chess_user -p chess_card_room
mysqldump -u chess_user -p chess_card_room > backup.sql

# 代码更新
cd /var/www/chess-room && git pull
source backend/venv/bin/activate
python manage.py migrate && systemctl restart chess-room

# 紧急重启
systemctl restart chess-room nginx mysql redis
```

---

## 联系支持

如遇到部署问题，请检查：
1. 服务器安全组是否开放 80、443、22 端口
2. 域名 DNS 是否解析到 182.92.187.104
3. .env 文件中的密钥配置是否正确
4. 各服务日志是否有错误信息

**祝您部署成功！** 🚀
