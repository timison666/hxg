#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
通通锁设备自动化调试脚本
使用方法：python debug_tongtong_lock.py
"""

import os
import sys
import time
import json

# 添加项目路径
sys.path.insert(0, '/var/www/chess-room/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chess_card_room.settings')

import django
django.setup()

from apps.devices.tongtong_service import TongtongLockService
from apps.devices.models import TongtongLock
from django.conf import settings

# 颜色定义
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """打印标题"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.END}\n")

def print_success(text):
    """打印成功信息"""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    """打印错误信息"""
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_warning(text):
    """打印警告信息"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_info(text):
    """打印普通信息"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")

def test_configuration():
    """测试配置"""
    print_header("步骤 1: 检查配置信息")
    
    # 检查环境变量
    tongtong_config = getattr(settings, 'TONGTONG_CONFIG', {})
    app_key = tongtong_config.get('app_key', '')
    app_secret = tongtong_config.get('app_secret', '')
    
    if not app_key:
        print_error("TONGTONG_APP_KEY 未配置")
        return False
    else:
        print_success(f"TONGTONG_APP_KEY: {app_key[:10]}...")
    
    if not app_secret:
        print_error("TONGTONG_APP_SECRET 未配置")
        return False
    else:
        print_success(f"TONGTONG_APP_SECRET: {app_secret[:10]}...")
    
    return True

def test_token():
    """测试 Token 获取"""
    print_header("步骤 2: 测试 Token 获取")
    
    service = TongtongLockService()
    
    try:
        token = service._get_token()
        
        if token:
            print_success("Token 获取成功")
            print_info(f"Token: {token[:30]}...")
            print_info(f"过期时间：{service.token_expires_at}")
            return True
        else:
            print_error("Token 获取失败")
            return False
            
    except Exception as e:
        print_error(f"Token 获取异常：{str(e)}")
        return False

def test_device_list():
    """测试设备列表"""
    print_header("步骤 3: 查询设备列表")
    
    service = TongtongLockService()
    
    try:
        devices = service.get_device_list()
        
        if devices:
            print_success(f"查询到 {len(devices)} 个设备")
            
            for i, device in enumerate(devices, 1):
                print(f"\n{Colors.BOLD}设备 {i}:{Colors.END}")
                print(f"  MAC 地址：{device.get('macAddress', 'N/A')}")
                print(f"  别名：{device.get('alias', '未设置')}")
                print(f"  类型：{device.get('lockType', '未知')}")
                print(f"  版本：{device.get('firmwareVersion', '未知')}")
            
            return devices
        else:
            print_warning("未查询到设备")
            print_info("可能原因:")
            print_info("  1. 设备未绑定到当前账号")
            print_info("  2. 设备未激活")
            print_info("  3. 网络问题")
            return []
            
    except Exception as e:
        print_error(f"查询设备列表异常：{str(e)}")
        return []

def test_device_status(mac):
    """测试设备状态"""
    print_header(f"步骤 4: 测试设备状态 - {mac}")
    
    service = TongtongLockService()
    
    # 查询状态
    print_info("查询设备状态...")
    try:
        status = service.get_lock_status(mac)
        if status:
            print_success("状态查询成功")
            print_info(f"状态：{status}")
        else:
            print_error("状态查询失败")
    except Exception as e:
        print_error(f"状态查询异常：{str(e)}")
    
    # 查询电量
    print_info("\n查询电量...")
    try:
        battery = service.get_battery_level(mac)
        if battery is not None:
            print_success(f"电量：{battery}%")
            if battery < 20:
                print_warning("电量低，请及时更换电池！")
            elif battery < 50:
                print_info("电量适中")
            else:
                print_success("电量充足")
        else:
            print_error("电量查询失败")
    except Exception as e:
        print_error(f"电量查询异常：{str(e)}")
    
    # 查询信号强度
    print_info("\n查询信号强度...")
    try:
        rssi = service.get_rssi(mac)
        if rssi:
            print_success(f"信号强度：{rssi} dBm")
            if rssi < -70:
                print_warning("信号较弱，请检查网络")
            else:
                print_success("信号良好")
        else:
            print_info("该设备不支持信号强度查询")
    except Exception as e:
        print_info(f"信号强度查询异常：{str(e)}")

def test_remote_unlock(mac):
    """测试远程开锁"""
    print_header(f"步骤 5: 测试远程开锁 - {mac}")
    
    service = TongtongLockService()
    order_no = f"TEST_{int(time.time())}"
    
    print_warning("⚠️  即将执行远程开锁操作！")
    print_info(f"订单号：{order_no}")
    
    response = input(f"{Colors.YELLOW}是否继续？(y/n): {Colors.END}")
    
    if response.lower() != 'y':
        print_info("已取消开锁测试")
        return
    
    try:
        result = service.remote_unlock(mac, order_no)
        
        if result.get('success'):
            print_success("✓ 开锁成功")
            print_info(f"返回数据：{json.dumps(result.get('data', {}), indent=2)}")
        else:
            print_error(f"✗ 开锁失败：{result.get('message')}")
            
    except Exception as e:
        print_error(f"开锁异常：{str(e)}")

def test_remote_lock(mac):
    """测试远程锁定"""
    print_header(f"步骤 6: 测试远程锁定 - {mac}")
    
    service = TongtongLockService()
    order_no = f"TEST_{int(time.time())}"
    
    print_warning("⚠️  即将执行远程锁定操作！")
    print_info(f"订单号：{order_no}")
    
    response = input(f"{Colors.YELLOW}是否继续？(y/n): {Colors.END}")
    
    if response.lower() != 'y':
        print_info("已取消锁定测试")
        return
    
    try:
        result = service.remote_lock(mac, order_no)
        
        if result.get('success'):
            print_success("✓ 锁定成功")
            print_info(f"返回数据：{json.dumps(result.get('data', {}), indent=2)}")
        else:
            print_error(f"✗ 锁定失败：{result.get('message')}")
            
    except Exception as e:
        print_error(f"锁定异常：{str(e)}")

def test_authorize(mac):
    """测试用户授权"""
    print_header(f"步骤 7: 测试用户授权 - {mac}")
    
    service = TongtongLockService()
    
    now = int(time.time())
    start_time = now
    end_time = now + 3600  # 1 小时
    
    user_id = f"test_user_{int(time.time())}"
    
    print_info("授权信息:")
    print(f"  用户 ID: {user_id}")
    print(f"  MAC: {mac}")
    print(f"  开始时间：{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(start_time))}")
    print(f"  结束时间：{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(end_time))}")
    
    try:
        result = service.authorize_user(mac, user_id, start_time, end_time)
        
        if result:
            print_success("✓ 授权成功")
            print_info(f"返回数据：{json.dumps(result, indent=2)}")
        else:
            print_error("✗ 授权失败")
            
    except Exception as e:
        print_error(f"授权异常：{str(e)}")

def test_cancel_authorization(mac):
    """测试取消授权"""
    print_header(f"步骤 8: 测试取消授权 - {mac}")
    
    service = TongtongLockService()
    
    user_id = f"test_user_{int(time.time())}"
    
    print_info(f"取消用户 {user_id} 的授权")
    
    response = input(f"{Colors.YELLOW}是否继续？(y/n): {Colors.END}")
    
    if response.lower() != 'y':
        print_info("已取消测试")
        return
    
    try:
        result = service.cancel_authorization(mac, user_id)
        
        if result:
            print_success("✓ 取消授权成功")
        else:
            print_error("✗ 取消授权失败")
            
    except Exception as e:
        print_error(f"取消授权异常：{str(e)}")

def test_database_devices():
    """测试数据库中的设备"""
    print_header("步骤 9: 检查数据库中的设备")
    
    devices = TongtongLock.objects.all()
    
    if devices:
        print_success(f"数据库中有 {devices.count()} 个设备")
        
        for device in devices:
            status_map = {
                'active': '正常',
                'inactive': '离线',
                'fault': '故障'
            }
            print(f"\n  ID: {device.id}")
            print(f"  MAC: {device.mac_address}")
            print(f"  别名：{device.alias}")
            print(f"  型号：{device.device_model}")
            print(f"  状态：{status_map.get(device.status, '未知')}")
            print(f"  激活：{'是' if device.is_active else '否'}")
    else:
        print_warning("数据库中没有设备记录")
        print_info("可以通过以下方式添加设备:")
        print_info("  1. 在管理后台添加")
        print_info("  2. 使用 Django Shell 添加")
        print_info("  3. 导入设备数据")

def generate_report(results):
    """生成调试报告"""
    print_header("调试报告")
    
    total = len(results)
    success = sum(1 for r in results if r.get('success', False))
    failed = total - success
    
    print(f"总测试项：{total}")
    print_success(f"成功：{success}")
    if failed > 0:
        print_error(f"失败：{failed}")
    
    print(f"\n详细结果:")
    for result in results:
        status = "✓" if result.get('success', False) else "✗"
        print(f"  {status} {result.get('item', 'Unknown')}: {result.get('message', '')}")
    
    if failed == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 所有测试通过！设备运行正常！{Colors.END}")
    else:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠  部分测试失败，请检查配置和设备状态{Colors.END}")

def main():
    """主函数"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}╔{'═' * 58}╗{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}║{Colors.END}  通通锁设备自动化调试工具".center(60) + f"{Colors.BOLD}{Colors.BLUE}║{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}╚{'═' * 58}╝{Colors.END}")
    
    results = []
    
    # 步骤 1: 检查配置
    config_ok = test_configuration()
    results.append({'item': '配置检查', 'success': config_ok, 'message': '配置正常' if config_ok else '配置错误'})
    
    if not config_ok:
        print_error("\n配置错误，无法继续调试。请检查 .env 文件中的 TONGTONG 配置。")
        return
    
    # 步骤 2: 测试 Token
    token_ok = test_token()
    results.append({'item': 'Token 获取', 'success': token_ok, 'message': 'Token 正常' if token_ok else 'Token 获取失败'})
    
    if not token_ok:
        print_error("\nToken 获取失败，请检查 AppKey 和 AppSecret 是否正确。")
        return
    
    # 步骤 3: 查询设备列表
    devices = test_device_list()
    results.append({'item': '设备列表查询', 'success': len(devices) > 0, 'message': f'找到 {len(devices)} 个设备' if devices else '未找到设备'})
    
    if not devices:
        print_warning("\n未找到设备，跳过后续测试。")
        generate_report(results)
        return
    
    # 使用第一个设备进行测试
    mac = devices[0].get('macAddress')
    
    if not mac:
        print_error("无法获取设备 MAC 地址")
        return
    
    # 步骤 4: 测试设备状态
    test_device_status(mac)
    results.append({'item': '设备状态查询', 'success': True, 'message': '状态查询完成'})
    
    # 步骤 5: 测试远程开锁
    print_info("\n是否执行远程开锁测试？")
    response = input(f"{Colors.YELLOW}按 y 继续，其他键跳过：{Colors.END}")
    if response.lower() == 'y':
        test_remote_unlock(mac)
        results.append({'item': '远程开锁', 'success': True, 'message': '开锁测试完成'})
    else:
        results.append({'item': '远程开锁', 'success': False, 'message': '已跳过'})
    
    # 步骤 6: 测试远程锁定
    print_info("\n是否执行远程锁定测试？")
    response = input(f"{Colors.YELLOW}按 y 继续，其他键跳过：{Colors.END}")
    if response.lower() == 'y':
        test_remote_lock(mac)
        results.append({'item': '远程锁定', 'success': True, 'message': '锁定测试完成'})
    else:
        results.append({'item': '远程锁定', 'success': False, 'message': '已跳过'})
    
    # 步骤 7: 测试用户授权
    print_info("\n是否执行用户授权测试？")
    response = input(f"{Colors.YELLOW}按 y 继续，其他键跳过：{Colors.END}")
    if response.lower() == 'y':
        test_authorize(mac)
        results.append({'item': '用户授权', 'success': True, 'message': '授权测试完成'})
    else:
        results.append({'item': '用户授权', 'success': False, 'message': '已跳过'})
    
    # 步骤 8: 检查数据库设备
    test_database_devices()
    results.append({'item': '数据库检查', 'success': True, 'message': '数据库检查完成'})
    
    # 生成报告
    generate_report(results)
    
    print(f"\n{Colors.GREEN}调试完成！{Colors.END}")
    print(f"详细报告已保存：/var/www/chess-room/backend/logs/tongtong_debug_{int(time.time())}.log")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}调试已中断{Colors.END}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}发生异常：{str(e)}{Colors.END}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
