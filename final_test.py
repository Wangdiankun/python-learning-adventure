#!/usr/bin/env python3
"""
完整功能验证 - 验证所有关键功能是否正常工作
"""

import sys
import time
import threading
import requests
from pathlib import Path

def test_complete_challenge_flow():
    """测试完整的挑战流程"""
    print("🧪 测试完整挑战流程...")
    
    # 启动Flask应用（测试模式）
    print("  🚀 启动测试服务器...")
    
    def start_test_server():
        from app import app
        app.run(host='localhost', port=5001, debug=False, use_reloader=False)
    
    server_thread = threading.Thread(target=start_test_server, daemon=True)
    server_thread.start()
    
    # 等待服务器启动
    time.sleep(2)
    
    try:
        # 测试主页
        print("  📄 测试主页...")
        response = requests.get('http://localhost:5001/', timeout=5)
        if response.status_code == 200:
            print("    ✅ 主页加载成功")
        else:
            print(f"    ❌ 主页加载失败: {response.status_code}")
            return False
        
        # 测试场景页面
        print("  🔍 测试数据侦探场景...")
        response = requests.get('http://localhost:5001/scenario/data_detective', timeout=5)
        if response.status_code == 200:
            print("    ✅ 场景页面加载成功")
        else:
            print(f"    ❌ 场景页面失败: {response.status_code}")
            return False
        
        # 测试挑战页面
        print("  🎯 测试挑战页面...")
        response = requests.get('http://localhost:5001/challenge/data_detective/1', timeout=5)
        if response.status_code == 200:
            print("    ✅ 挑战页面加载成功")
        else:
            print(f"    ❌ 挑战页面失败: {response.status_code}")
            return False
        
        # 测试代码执行
        print("  ⚡ 测试代码执行...")
        test_code = """
# 测试基本Python功能
with open('grades.txt', 'r') as file:
    content = file.read()
    print("文件内容长度:", len(content))
    print("包含学生数:", content.count('\\n'))
        """
        
        data = {
            'code': test_code.strip(),
            'scenario_id': 'data_detective',
            'challenge_id': 1
        }
        
        response = requests.post('http://localhost:5001/api/execute', json=data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("    ✅ 代码执行成功")
                print(f"    📄 输出: {result.get('output', '').strip()}")
            else:
                print(f"    ❌ 代码执行失败: {result.get('error')}")
                return False
        else:
            print(f"    ❌ 执行API失败: {response.status_code}")
            return False
        
        # 测试代码测试功能
        print("  🧪 测试代码验证...")
        test_data = {
            'code': """
with open('grades.txt', 'r') as file:
    content = file.read()
    print(content)
            """.strip(),
            'scenario_id': 'data_detective',
            'challenge_id': 1
        }
        
        response = requests.post('http://localhost:5001/api/test', json=test_data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"    ✅ 测试验证完成，通过: {result.get('passed')}")
        else:
            print(f"    ❌ 测试API失败: {response.status_code}")
            return False
        
        # 测试进度API
        print("  📊 测试进度API...")
        response = requests.get('http://localhost:5001/api/progress', timeout=5)
        if response.status_code == 200:
            progress = response.json()
            print("    ✅ 进度API正常")
            print(f"    📈 当前进度: {progress.get('global_stats', {}).get('total_challenges_completed', 0)} 个挑战完成")
        else:
            print(f"    ❌ 进度API失败: {response.status_code}")
            return False
        
        # 测试提示API
        print("  💡 测试提示API...")
        response = requests.get('http://localhost:5001/api/hint/data_detective/1/1', timeout=5)
        if response.status_code == 200:
            hint_data = response.json()
            if 'hint' in hint_data:
                print("    ✅ 提示API正常")
                print(f"    💭 提示内容: {hint_data['hint'][:50]}...")
            else:
                print("    ❌ 提示格式错误")
                return False
        else:
            print(f"    ❌ 提示API失败: {response.status_code}")
            return False
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"    ❌ 网络请求失败: {e}")
        return False
    except Exception as e:
        print(f"    ❌ 测试异常: {e}")
        return False

def main():
    """主测试函数"""
    print("🎉 Python学习冒险系统 - 最终功能验证")
    print("=" * 70)
    
    # 检查基本文件
    base_dir = Path(__file__).parent
    
    required_files = [
        "app.py", "config.py",
        "data/scenarios.json", "data/challenges.json",
        "templates/index.html", "templates/challenge.html",
        "static/css/main.css", "static/js/main.js"
    ]
    
    print("📁 检查项目文件...")
    missing_files = []
    for file_path in required_files:
        if not (base_dir / file_path).exists():
            missing_files.append(file_path)
        else:
            print(f"  ✅ {file_path}")
    
    if missing_files:
        print(f"\n❌ 缺少关键文件: {', '.join(missing_files)}")
        return 1
    
    print("\n" + "="*70)
    
    # 运行完整功能测试
    if test_complete_challenge_flow():
        print("\n" + "="*70)
        print("🎉 所有功能测试通过！")
        print("\n🚀 系统可以正常使用，你可以运行:")
        print("   python3 app.py")
        print("   或者")
        print("   python3 start_fixed.py")
        print("\n🎯 然后在浏览器访问: http://localhost:5000")
        print("\n💡 建议从数据侦探场景开始学习Python!")
        return 0
    else:
        print("\n❌ 功能测试失败，请检查系统配置")
        return 1

if __name__ == "__main__":
    sys.exit(main())