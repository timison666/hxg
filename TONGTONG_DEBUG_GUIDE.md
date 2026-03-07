# 通通锁设备调试指南

## 调试前准备

### 1. 确认配置信息

在开始调试前，请确保已在服务器的 `.env` 文件中配置通通锁密钥：

```bash
# SSH 登录服务器
ssh root@182.92.187.104

# 编辑配置文件
vim /var/www/chess-room/backend/.env

# 确保包含以下配置：
TONGTONG_APP_KEY=你的 AppKey
TONGTONG_APP_SECRET=你的 AppSecret
```

**如何获取密钥：**
1. 访问 [通通锁开放平台](https://www.tongtong.ai/)
2. 登录账号
3. 进入「开发者中心」→「我的应用」
4. 创建应用，获取 `AppKey` 和 `AppSecret`

---

## 调试工具

### 方式一：使用 Django Shell（推荐）

```bash
# SSH 登录服务器
ssh root@182.92.187.104

# 进入项目目录
cd /var/www/chess-room/backend

# 激活虚拟环境
source venv/bin/activate

# 启动 Django Shell
python manage.py shell
```

**在 Shell 中执行调试命令：**

```python
from apps.devices.tongtong_service import TongtongLockService
from apps.devices.models import TongtongLock

# 创建服务实例
service = TongtongLockService()

# 测试 1: 获取 Token
print("正在获取 Token...")
token = service._get_token()
print(f"Token: {token}")
print(f"Token 过期时间：{service.token_expires_at}")

# 测试 2: 查询设备列表
print("\n正在查询设备列表...")
devices = service.get_device_list()
print(f"设备数量：{len(devices)}")
for device in devices:
    print(f"  - MAC: {device.get('macAddress')}, 名称：{device.get('alias')}")

# 测试 3: 查询单个设备状态
if devices:
    mac = devices[0].get('macAddress')
    print(f"\n查询设备 {mac} 的状态...")
    status = service.get_lock_status(mac)
    print(f"设备状态：{status}")
    
    # 查询电量
    battery = service.get_battery_level(mac)
    print(f"电量：{battery}%")
```

---

### 方式二：使用管理 API 接口

#### 1. 查询设备列表

```bash
# 获取访问 Token（先登录管理后台）
curl -X POST https://zzlm.gz.cn/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin@123456"}'

# 假设返回的 token 是：eyJ0eXAiOiJKV1QiLCJhbGc...

# 查询所有通通锁设备
curl -X GET https://zzlm.gz.cn/api/devices/tongtong/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

#### 2. 测试远程开锁

```bash
# 假设设备 ID 为 1
curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/unlock/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{"order_no":"TEST001"}'
```

#### 3. 测试远程锁定

```bash
curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/lock/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{"order_no":"TEST001"}'
```

#### 4. 查询电量

```bash
curl -X GET https://zzlm.gz.cn/api/devices/tongtong/1/battery/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

#### 5. 用户授权（时段授权）

```bash
curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/authorize/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "start_time": 1709791200,
    "end_time": 1709798400
  }'
```

---

### 方式三：使用 Python 测试脚本

创建一个测试脚本 `test_tongtong.py`：

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
通通锁设备调试脚本
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, '/var/www/chess-room/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chess_card_room.settings')
django.setup()

from apps.devices.tongtong_service import TongtongLockService
from apps.devices.models import TongtongLock

def test_token():
    """测试 Token 获取"""
    print("=" * 50)
    print("测试 1: Token 获取")
    print("=" * 50)
    
    service = TongtongLockService()
    token = service._get_token()
    
    if token:
        print(f"✓ Token 获取成功")
        print(f"  Token: {token[:30]}...")
        print(f"  过期时间：{service.token_expires_at}")
    else:
        print(f"✗ Token 获取失败")
    
    return token

def test_device_list():
    """测试设备列表查询"""
    print("\n" + "=" * 50)
    print("测试 2: 设备列表查询")
    print("=" * 50)
    
    service = TongtongLockService()
    devices = service.get_device_list()
    
    if devices:
        print(f"✓ 查询到 {len(devices)} 个设备")
        for i, device in enumerate(devices, 1):
            print(f"\n设备 {i}:")
            print(f"  MAC 地址：{device.get('macAddress')}")
            print(f"  别名：{device.get('alias', '未设置')}")
            print(f"  类型：{device.get('lockType', '未知')}")
    else:
        print(f"✗ 未查询到设备，请检查设备是否已绑定")
    
    return devices

def test_single_device(mac):
    """测试单个设备功能"""
    print("\n" + "=" * 50)
    print(f"测试 3: 单个设备测试 - {mac}")
    print("=" * 50)
    
    service = TongtongLockService()
    
    # 查询状态
    print("\n[1] 查询设备状态")
    status = service.get_lock_status(mac)
    if status:
        print(f"✓ 状态查询成功")
        print(f"  状态：{status}")
    else:
        print(f"✗ 状态查询失败")
    
    # 查询电量
    print("\n[2] 查询电量")
    battery = service.get_battery_level(mac)
    if battery is not None:
        print(f"✓ 电量查询成功")
        print(f"  电量：{battery}%")
        if battery < 20:
            print(f"  ⚠️  电量低，请及时更换电池！")
    else:
        print(f"✗ 电量查询失败")
    
    # 测试开锁（谨慎使用）
    print("\n[3] 测试远程开锁")
    response = input("  是否执行开锁测试？(y/n): ")
    if response.lower() == 'y':
        result = service.remote_unlock(mac, f"TEST_{int(time.time())}")
        if result.get('success'):
            print(f"✓ 开锁成功")
        else:
            print(f"✗ 开锁失败：{result.get('message')}")
    
    # 测试锁定
    print("\n[4] 测试远程锁定")
    response = input("  是否执行锁定测试？(y/n): ")
    if response.lower() == 'y':
        result = service.remote_lock(mac, f"TEST_{int(time.time())}")
        if result.get('success'):
            print(f"✓ 锁定成功")
        else:
            print(f"✗ 锁定失败：{result.get('message')}")

def test_authorize():
    """测试用户授权"""
    print("\n" + "=" * 50)
    print("测试 4: 用户授权测试")
    print("=" * 50)
    
    import time
    service = TongtongLockService()
    
    # 获取第一个设备
    devices = service.get_device_list()
    if not devices:
        print("✗ 没有可用设备")
        return
    
    mac = devices[0].get('macAddress')
    
    # 设置授权时段（当前时间往后 1 小时）
    now = int(time.time())
    start_time = now
    end_time = now + 3600  # 1 小时后
    
    print(f"\n授权信息:")
    print(f"  MAC: {mac}")
    print(f"  用户 ID: test_user_001")
    print(f"  开始时间：{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(start_time))}")
    print(f"  结束时间：{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(end_time))}")
    
    result = service.authorize_user(mac, 'test_user_001', start_time, end_time)
    
    if result:
        print(f"✓ 授权成功")
    else:
        print(f"✗ 授权失败")

def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("       通通锁设备调试工具")
    print("=" * 60)
    
    # 测试 1: Token
    test_token()
    
    # 测试 2: 设备列表
    devices = test_device_list()
    
    # 测试 3: 单个设备
    if devices:
        mac = devices[0].get('macAddress')
        test_single_device(mac)
    
    # 测试 4: 授权
    test_authorize()
    
    print("\n" + "=" * 60)
    print("调试完成！")
    print("=" * 60)

if __name__ == '__main__':
    import time
    main()
```

**使用方法：**

```bash
# SSH 登录服务器
ssh root@182.92.187.104

# 进入目录
cd /var/www/chess-room/backend

# 激活虚拟环境
source venv/bin/activate

# 运行测试脚本
python test_tongtong.py
```

---

## 常见问题排查

### 问题 1: Token 获取失败

**错误信息：**
```
Failed to get token: 401 Unauthorized
```

**原因：**
- AppKey 或 AppSecret 配置错误
- 账号密码错误
- 网络问题

**解决方法：**

```bash
# 1. 检查 .env 配置
cat /var/www/chess-room/backend/.env | grep TONGTONG

# 2. 验证配置是否正确
# 登录通通锁开放平台核对密钥

# 3. 测试网络连通性
curl https://api.tongtong.ai

# 4. 重启服务
systemctl restart chess-room
```

---

### 问题 2: 设备列表为空

**错误信息：**
```
设备数量：0
```

**原因：**
- 设备未绑定到当前账号
- MAC 地址录入错误
- 设备未激活

**解决方法：**

1. **确认设备已绑定：**
   - 登录通通锁 APP
   - 查看设备列表
   - 确认设备已绑定到您的账号

2. **在管理后台添加设备：**

```bash
# 进入 Django Shell
cd /var/www/chess-room/backend
source venv/bin/activate
python manage.py shell
```

```python
from apps.devices.models import TongtongLock

# 添加设备
lock = TongtongLock.objects.create(
    mac_address='AA:BB:CC:DD:EE:FF',  # 设备 MAC 地址
    alias='测试门锁 1 号',
    device_model='TT-Standard',
    is_active=True
)
print(f"设备已添加，ID: {lock.id}")
```

---

### 问题 3: 开锁失败

**错误信息：**
```
开锁失败：设备离线
```

**原因：**
- 设备未联网
- WiFi 信号弱
- 设备电量低

**解决方法：**

```bash
# 1. 检查设备电量
python manage.py shell
```

```python
from apps.devices.tongtong_service import TongtongLockService
service = TongtongLockService()
battery = service.get_battery_level('AA:BB:CC:DD:EE:FF')
print(f"电量：{battery}%")
```

如果电量 < 20%，请更换电池。

```bash
# 2. 检查设备网络
# 确认设备已连接到正确的 WiFi 网络
# 可以尝试重启设备
```

---

### 问题 4: 授权失败

**错误信息：**
```
授权失败：用户 ID 无效
```

**原因：**
- 用户 ID 格式错误
- 时段设置不合理

**解决方法：**

```python
import time
from apps.devices.tongtong_service import TongtongLockService

service = TongtongLockService()

# 正确的时间戳格式（秒）
now = int(time.time())
start_time = now  # 立即开始
end_time = now + 7200  # 2 小时后

# 用户 ID 建议使用字母数字组合
user_id = 'user_20260307_001'

result = service.authorize_user(
    'AA:BB:CC:DD:EE:FF',
    user_id,
    start_time,
    end_time
)

print(f"授权结果：{result}")
```

---

## 完整调试流程（推荐）

### 第一步：准备工作

```bash
# 1. SSH 登录服务器
ssh root@182.92.187.104

# 2. 检查配置
cat /var/www/chess-room/backend/.env | grep TONGTONG

# 3. 确保服务运行
systemctl status chess-room
systemctl status mysql
systemctl status redis
```

### 第二步：添加设备

```bash
# 进入 Django 管理
cd /var/www/chess-room/backend
source venv/bin/activate
python manage.py shell
```

```python
from apps.devices.models import TongtongLock

# 添加设备（替换成实际的 MAC 地址）
lock = TongtongLock.objects.create(
    mac_address='AA:BB:CC:DD:EE:FF',
    alias='1 号包间门锁',
    device_model='TT-Standard',
    is_active=True
)
print(f"✓ 设备已添加：{lock.id}")
```

### 第三步：测试连接

```python
from apps.devices.tongtong_service import TongtongLockService

service = TongtongLockService()

# 测试 Token
token = service._get_token()
print(f"✓ Token: {token[:30]}...")

# 测试设备列表
devices = service.get_device_list()
print(f"✓ 设备数量：{len(devices)}")

# 测试单个设备
if devices:
    mac = devices[0]['macAddress']
    status = service.get_lock_status(mac)
    print(f"✓ 设备状态：{status}")
    
    battery = service.get_battery_level(mac)
    print(f"✓ 电量：{battery}%")
```

### 第四步：测试开锁

```python
# 测试远程开锁
result = service.remote_unlock(mac, 'TEST_001')
print(f"开锁结果：{result}")

# 测试远程锁定
result = service.remote_lock(mac, 'TEST_001')
print(f"锁定结果：{result}")
```

### 第五步：测试授权

```python
import time

now = int(time.time())
result = service.authorize_user(
    mac,
    'test_user_001',
    now,
    now + 3600  # 1 小时
)
print(f"授权结果：{result}")
```

### 第六步：通过 API 测试

```bash
# 退出 Shell
exit()

# 获取登录 Token
curl -X POST https://zzlm.gz.cn/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin@123456"}'

# 假设返回 token 为：abc123...

# 查询设备列表
curl -X GET https://zzlm.gz.cn/api/devices/tongtong/ \
  -H "Authorization: Bearer abc123..."

# 测试开锁（假设设备 ID 为 1）
curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/unlock/ \
  -H "Authorization: Bearer abc123..." \
  -H "Content-Type: application/json" \
  -d '{"order_no":"TEST_001"}'
```

---

## 调试记录表

| 测试项目 | 结果 | 备注 |
|---------|------|------|
| Token 获取 | □ 成功 □ 失败 | |
| 设备列表查询 | □ 成功 □ 失败 | 设备数量：___ |
| 设备状态查询 | □ 成功 □ 失败 | 设备 MAC: ___ |
| 电量查询 | □ 成功 □ 失败 | 电量：___% |
| 远程开锁 | □ 成功 □ 失败 | |
| 远程锁定 | □ 成功 □ 失败 | |
| 用户授权 | □ 成功 □ 失败 | |
| API 接口调用 | □ 成功 □ 失败 | |

---

## 快速命令汇总

```bash
# 查看设备列表
ssh root@182.92.187.104 "cd /var/www/chess-room/backend && source venv/bin/activate && python manage.py shell -c \"from apps.devices.models import TongtongLock; print('\\n'.join([f'{l.id}: {l.mac_address} - {l.alias}' for l in TongtongLock.objects.all()]))\""

# 查看设备状态
ssh root@182.92.187.104 "curl -X GET https://zzlm.gz.cn/api/devices/tongtong/ -H 'Authorization: Bearer YOUR_TOKEN'"

# 测试开锁
ssh root@182.92.187.104 "curl -X POST https://zzlm.gz.cn/api/devices/tongtong/1/unlock/ -H 'Authorization: Bearer YOUR_TOKEN' -H 'Content-Type: application/json' -d '{\"order_no\":\"TEST\"}'"

# 查看日志
ssh root@182.92.187.104 "tail -f /var/www/chess-room/backend/logs/debug.log | grep tongtong"
```

---

## 联系技术支持

如果遇到无法解决的问题，请提供以下信息：

1. **设备信息：**
   - 设备型号
   - MAC 地址
   - 固件版本

2. **错误信息：**
   - 完整的错误日志
   - 操作步骤

3. **环境信息：**
   - Django 版本
   - Python 版本
   - 服务器系统

**通通锁技术支持：**
- 官网：https://www.tongtong.ai/
- 文档：https://open.tongtong.ai/
- 邮箱：support@tongtong.ai

---

祝您调试顺利！🔧🔓
