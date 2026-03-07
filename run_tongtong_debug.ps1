# 通通锁自动化调试执行脚本

Write-Host "========================================" -ForegroundColor Green
Write-Host "通通锁设备自动化调试" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

$SERVER = "182.92.187.104"
$USER = "root"

Write-Host "服务器：$SERVER" -ForegroundColor Cyan
Write-Host "用户：$USER" -ForegroundColor Cyan
Write-Host ""

# SSH 命令
$sshCommand = @"
ssh $USER@$SERVER "
cd /var/www/chess-room/backend;
source venv/bin/activate;
wget https://raw.githubusercontent.com/timison666/hxg/main/debug_tongtong_lock.py -O debug_tongtong_lock.py;
python debug_tongtong_lock.py
"
"@

Write-Host "正在执行远程调试..." -ForegroundColor Yellow
Write-Host ""

# 执行 SSH
Invoke-Expression $sshCommand

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "调试完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
