# 通通锁调试 - 快速开始

## 🚀 3 分钟快速调试

### 方式一：自动化脚本（最简单）

#### 步骤 1: SSH 登录服务器

```powershell
# 在本地 PowerShell 执行
ssh root@182.92.187.104
# 密码：Aa@5201314
```

#### 步骤 2: 下载调试脚本

```bash
cd /var/www/chess-room/backend
wget https://raw.githubusercontent.com/timison666/hxg/main/debug_tongtong_lock.py
```

#### 步骤 3: 运行脚本

```bash
source venv/bin/activate
python debug_tongtong_lock.py
```

**脚本会自动执行以下测试：**
1. ✅ 检查配置信息
2. ✅ 获取 Token
3. ✅ 查询设备列表
4. ✅ 查询设备状态
5. ✅ 查询电量
6. ✅ 远程开锁测试（需确认）
7. ✅ 远程锁定测试（需确认）
8. ✅ 用户授权测试
9. ✅ 生成调试报告

---

### 方式二：手动调试（可控性强）

#### 快速测试命令

```bash
# SSH 登录
ssh root@182.92.187.104

# 进入项目
cd /var/www/chess-room/backend
source venv/bin/activate

# 启动 Django Shell
python manage.py shell
```

**在 Shell 中执行：**

```python
from apps.devices.tongtong_service import TongtongLockService

# 创建服务实例
service = TongtongLockService()

# 1. 测试 Token
token = service._get_token()
print(f"Token: {token}")

# 2. 查询设备列表
devices = service.get_device_list()
print(f"设备数量：{len(devices)}")

# 3. 查询单个设备状态
if devices:
    mac = devices[0]['macAddress']
    status = service.get_lock_status(mac)
    print(f"状态：{status}")
    
    battery = service.get_battery_level(mac)
    print(f"电量：{battery}%")
```

---

### 方式三：通过 API 接口测试

#### 1. 获取登录 Token

```bash
curl -X POST https://zzlm.gz.cn/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin@123456"}'
```

#### 2. 查询设备列表

```bash
curl -X GET https://zzlm.gz.cn/api/devices/tongtong/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### 3. 测试开锁

```bash
curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/unlock/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"order_no":"TEST_001"}'
```

#### 4. 测试锁定

```bash
curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/lock/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"order_no":"TEST_001"}'
```

---

## 📋 调试前检查清单

### 1. 确认配置正确

```bash
# 检查 .env 配置
ssh root@182.92.187.104 "cat /var/www/chess-room/backend/.env | grep TONGTONG"
```

应该看到：
```
TONGTONG_APP_KEY=你的 AppKey
TONGTONG_APP_SECRET=你的 AppSecret
```

**如何获取密钥：**
1. 访问 https://www.tongtong.ai/
2. 登录账号
3. 开发者中心 → 我的应用
4. 创建应用，获取密钥

### 2. 确认服务运行

```bash
# 检查 Django 服务
ssh root@182.92.187.104 "systemctl status chess-room"

# 检查 MySQL
ssh root@182.92.187.104 "systemctl status mysql"

# 检查 Redis
ssh root@182.92.187.104 "systemctl status redis"
```

### 3. 确认设备已绑定

- 打开通通锁 APP
- 查看设备列表
- 确认设备已绑定到您的账号

---

## 🔧 常见问题快速解决

### 问题 1: Token 获取失败

```bash
# 解决步骤
ssh root@182.92.187.104

# 1. 检查配置
cat /var/www/chess-room/backend/.env | grep TONGTONG

# 2. 测试网络
curl https://api.tongtong.ai

# 3. 重启服务
systemctl restart chess-room
```

### 问题 2: 没有找到设备

```bash
# 在 Django Shell 中添加设备
cd /var/www/chess-room/backend
source venv/bin/activate
python manage.py shell
```

```python
from apps.devices.models import TongtongLock

# 添加设备
lock = TongtongLock.objects.create(
    mac_address='AA:BB:CC:DD:EE:FF',  # 替换成实际 MAC
    alias='测试门锁',
    device_model='TT-Standard',
    is_active=True
)
print(f"设备已添加，ID: {lock.id}")
```

### 问题 3: 设备离线

```bash
# 检查电量
python manage.py shell
```

```python
from apps.devices.tongtong_service import TongtongLockService
service = TongtongLockService()
battery = service.get_battery_level('AA:BB:CC:DD:EE:FF')
print(f"电量：{battery}%")
```

如果电量 < 20%，请更换电池。

---

## 📊 调试报告模板

完成调试后，填写以下报告：

```
通通锁调试报告
==============

调试时间：2026-03-07 HH:MM:SS
调试人员：___________

配置检查:
  □ TONGTONG_APP_KEY 已配置
  □ TONGTONG_APP_SECRET 已配置
  □ 网络连接正常

功能测试:
  □ Token 获取成功
  □ 设备列表查询成功（数量：___）
  □ 设备状态查询成功
  □ 电量查询成功（电量：___%）
  □ 远程开锁成功
  □ 远程锁定成功
  □ 用户授权成功

设备信息:
  设备 1:
    MAC: ________________
    别名：_______________
    型号：_______________
    状态：□正常 □离线 □故障
    
问题记录:
  1. ________________
  2. ________________

解决方案:
  1. ________________
  2. ________________

结论:
  □ 所有测试通过，设备运行正常
  □ 部分测试失败，需要进一步处理
  □ 调试失败，需要技术支持
```

---

## 🎯 推荐调试流程

**首次调试推荐流程：**

1. **准备阶段（5 分钟）**
   - SSH 登录服务器
   - 检查配置
   - 确认服务运行

2. **自动测试（3 分钟）**
   - 运行自动化脚本
   - 查看测试结果

3. **手动验证（5 分钟）**
   - 对失败项进行手动测试
   - 记录错误信息

4. **问题解决（10 分钟）**
   - 根据错误提示修复
   - 重新测试

5. **生成报告（2 分钟）**
   - 填写调试报告
   - 保存日志

**总计：约 25 分钟**

---

## 📞 获取帮助

### 文档资源
- 📖 [完整调试指南](file://d:\QP\TONGTONG_DEBUG_GUIDE.md)
- 📖 [部署指南](file://d:\QP\DEPLOY_ALIYUN.md)
- 📖 [项目总览](file://d:\QP\README.md)

### 在线资源
- GitHub: https://github.com/timison666/hxg
- 通通锁官网：https://www.tongtong.ai/
- 通通锁开放平台：https://open.tongtong.ai/

### 技术支持
- 通通锁客服：support@tongtong.ai
- 项目问题：查看 GitHub Issues

---

## ⚡ 一键调试命令

```bash
# 完整调试流程（复制粘贴即可）
ssh root@182.92.187.104 << 'EOF'
cd /var/www/chess-room/backend
source venv/bin/activate
wget https://raw.githubusercontent.com/timison666/hxg/main/debug_tongtong_lock.py
python debug_tongtong_lock.py
EOF
```

---

**祝您调试顺利！** 🔧🔓

如有任何问题，请随时询问，我会立即帮您解决！
