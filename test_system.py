#!/usr/bin/env python3
"""
系统测试脚本 - 验证核心功能是否正常
"""

import sys
import os
from pathlib import Path

def test_imports():
    """测试所有模块导入"""
    print("🧪 测试模块导入...")
    
    try:
        from config import Config
        print("  ✅ Config模块")
        
        from utils.code_executor import CodeExecutor  
        print("  ✅ CodeExecutor模块")
        
        from utils.progress_manager import ProgressManager
        print("  ✅ ProgressManager模块")
        
        return True
    except ImportError as e:
        print(f"  ❌ 导入失败: {e}")
        return False

def test_data_files():
    """测试数据文件"""
    print("\n📁 测试数据文件...")
    
    base_dir = Path(__file__).parent
    required_files = [
        "data/scenarios.json",
        "data/challenges.json", 
        "data/progress.json",
        "assets/sample_data/grades.txt",
        "app.py"
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = base_dir / file_path
        if full_path.exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} - 文件不存在")
            all_exist = False
    
    return all_exist

def test_code_execution():
    """测试代码执行功能"""
    print("\n⚡ 测试代码执行...")
    
    try:
        from utils.code_executor import CodeExecutor
        
        executor = CodeExecutor(timeout=5)
        
        # 测试简单代码
        test_code = "print('Hello, Python!')\nresult = 2 + 3\nprint(f'2 + 3 = {result}')"
        work_dir = Path(__file__).parent / "user_code" / "test"
        work_dir.mkdir(parents=True, exist_ok=True)
        
        result = executor.execute_code(test_code, str(work_dir))
        
        if result['success']:
            print("  ✅ 代码执行成功")
            print(f"  📄 输出: {result['output'].strip()}")
            return True
        else:
            print(f"  ❌ 代码执行失败: {result['error']}")
            return False
            
    except Exception as e:
        print(f"  ❌ 测试异常: {e}")
        return False

def test_progress_manager():
    """测试进度管理"""
    print("\n📊 测试进度管理...")
    
    try:
        from utils.progress_manager import ProgressManager
        
        # 创建临时进度文件
        temp_progress = Path(__file__).parent / "test_progress.json"
        manager = ProgressManager(str(temp_progress))
        
        # 测试完成挑战
        achievements = manager.complete_challenge("data_detective", 1, 100, 10)
        
        # 检查进度更新
        progress = manager.get_scenario_progress("data_detective")
        
        if progress.get('total_points', 0) > 0:
            print("  ✅ 进度管理正常")
            print(f"  📈 获得积分: {progress['total_points']}")
            
            # 清理测试文件
            if temp_progress.exists():
                temp_progress.unlink()
            
            return True
        else:
            print("  ❌ 进度更新失败")
            return False
            
    except Exception as e:
        print(f"  ❌ 测试异常: {e}")
        return False

def test_flask_app():
    """测试Flask应用基本功能"""
    print("\n🌐 测试Flask应用...")
    
    try:
        # 这里只测试导入，不实际启动服务器
        from app import app
        
        with app.test_client() as client:
            # 测试首页
            response = client.get('/')
            if response.status_code == 200:
                print("  ✅ 首页路由正常")
            else:
                print(f"  ❌ 首页返回状态: {response.status_code}")
                return False
            
            # 测试API
            response = client.get('/api/progress')
            if response.status_code == 200:
                print("  ✅ API路由正常")
                return True
            else:
                print(f"  ❌ API返回状态: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"  ❌ Flask测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 Python学习冒险系统 - 系统测试")
    print("=" * 50)
    
    tests = [
        ("模块导入", test_imports),
        ("数据文件", test_data_files),
        ("代码执行", test_code_execution),
        ("进度管理", test_progress_manager),
        ("Flask应用", test_flask_app)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            print()  # 空行分隔
        except Exception as e:
            print(f"❌ {test_name}测试异常: {e}\n")
    
    print("=" * 50)
    print(f"📋 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统可以正常使用")
        print("\n🎯 你可以运行以下命令启动系统:")
        print("   python start.py")
        return 0
    else:
        print("⚠️ 部分测试失败，请检查系统配置")
        return 1

if __name__ == "__main__":
    sys.exit(main())