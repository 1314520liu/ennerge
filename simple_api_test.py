#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单API接口测试工具

这个脚本用于测试教室人体检测系统的所有API接口
使用方法：python simple_api_test.py
"""

import requests
import json
import time
from datetime import datetime

# 配置信息
BASE_URL = "http://localhost:5300"  # API服务地址
API_KEY = "jingyingnengyuanjiance"  # API密钥

# 请求头
headers = {
    "Content-Type": "application/json",
    "X-API-Key": API_KEY
}

def print_separator(title):
    """打印分隔线"""
    print("\n" + "="*50)
    print(f" {title} ")
    print("="*50)

def print_result(response):
    """打印请求结果"""
    print(f"状态码: {response.status_code}")
    try:
        result = response.json()
        print(f"响应内容: {json.dumps(result, ensure_ascii=False, indent=2)}")
    except:
        print(f"响应内容: {response.text}")
    print("-"*30)

def test_health_check():
    """测试健康检查接口"""
    print_separator("健康检查接口测试")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_root():
    """测试根路径接口"""
    print_separator("根路径接口测试")
    try:
        response = requests.get(f"{BASE_URL}/")
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_detect():
    """测试人体检测接口"""
    print_separator("人体检测接口测试")
    try:
        response = requests.get(f"{BASE_URL}/api/detect", headers=headers)
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_batch_detect():
    """测试批量检测接口"""
    print_separator("批量检测接口测试")
    try:
        # 测试数据
        test_data = {
            "cameras": [
                {
                    "rtsp_url": "rtsp://10.112.7.81:554/live/ch4_1",
                    "camera_id": "test_camera_1",
                    "name": "测试摄像头1",
                    "location": "测试位置1"
                }
            ],
            "options": {
                "timeout": 10,
                "parallel": True,
                "fail_fast": False
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/detect/batch", 
            headers=headers,
            json=test_data
        )
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_camera_config():
    """测试摄像头配置接口"""
    print_separator("摄像头配置接口测试")
    try:
        # 测试数据
        config_data = {
            "rtsp_url": "rtsp://10.112.7.81:554/live/ch4_1"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/camera/config", 
            headers=headers,
            json=config_data
        )
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_system_status():
    """测试系统状态接口"""
    print_separator("系统状态接口测试")
    try:
        response = requests.get(f"{BASE_URL}/api/system/status", headers=headers)
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_logs():
    """测试日志接口"""
    print_separator("日志文件列表接口测试")
    try:
        response = requests.get(f"{BASE_URL}/api/logs", headers=headers)
        print_result(response)
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始测试教室人体检测系统API接口")
    print(f"📍 服务地址: {BASE_URL}")
    print(f"🔑 API密钥: {API_KEY}")
    print(f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 测试结果统计
    test_results = []
    
    # 执行所有测试
    tests = [
        ("健康检查", test_health_check),
        ("根路径", test_root),
        ("人体检测", test_detect),
        ("批量检测", test_batch_detect),
        ("摄像头配置", test_camera_config),
        ("系统状态", test_system_status),
        ("日志列表", test_logs)
    ]
    
    for test_name, test_func in tests:
        print(f"\n🔍 正在测试: {test_name}")
        try:
            result = test_func()
            test_results.append((test_name, result))
            if result:
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
            test_results.append((test_name, False))
        
        # 每个测试之间稍作停顿
        time.sleep(1)
    
    # 输出测试总结
    print_separator("测试结果总结")
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    print(f"📊 测试统计:")
    print(f"   总测试数: {total}")
    print(f"   通过数量: {passed}")
    print(f"   失败数量: {total - passed}")
    print(f"   通过率: {passed/total*100:.1f}%")
    
    print(f"\n📋 详细结果:")
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"   {test_name}: {status}")
    
    if passed == total:
        print(f"\n🎉 所有测试都通过了！系统运行正常。")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败，请检查系统状态。")
    
    print(f"\n💡 提示:")
    print(f"   - 如果检测接口失败，请确保摄像头连接正常")
    print(f"   - 如果出现401错误，请检查API密钥是否正确")
    print(f"   - 如果出现503错误，请等待几秒后重试（摄像头初始化需要时间）")
    print(f"   - 更多信息请查看API文档: {BASE_URL}/docs")

if __name__ == "__main__":
    main()