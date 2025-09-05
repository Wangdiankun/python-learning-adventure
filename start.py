#!/usr/bin/env python3
"""
Python学习冒险系统 - 一键启动脚本
"""

import sys
import subprocess
import webbrowser
import threading
import time
from pathlib import Path

def print_banner():
    """显示启动横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🐍 Python学习冒险系统                      ║
║                                                              ║
║  通过实战场景掌握Python编程，从小白到高手的进阶之路            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_python_version():
    """检查Python版本"""
    print("🔍 检查Python环境...")
    
    if sys.version_info < (3, 7):
        print("❌ 错误：需要Python 3.7或更高版本")
        print(f"   当前版本：Python {sys.version}")
        print("   请升级Python后重试")
        return False
    
    print(f"✅ Python版本检查通过：{sys.version.split()[0]}")
    return True

def check_and_install_dependencies():
    """检查并安装依赖"""
    print("\n📦 检查项目依赖...")
    
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ 未找到requirements.txt文件")
        return False
    
    try:
        # 检查是否已安装Flask
        import flask
        print("✅ 核心依赖已安装")
        return True
    except ImportError:
        print("📥 正在安装依赖包...")
        try:
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
            ], check=True, capture_output=True, text=True)
            
            print("✅ 依赖安装完成")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ 依赖安装失败：{e}")
            print("请手动执行：pip install -r requirements.txt")
            return False

def initialize_data_files():
    """初始化数据文件"""
    print("\n📁 初始化项目数据...")
    
    base_dir = Path(__file__).parent
    directories = [
        base_dir / "data",
        base_dir / "user_code",
        base_dir / "user_code" / "data_detective",
        base_dir / "assets",
        base_dir / "assets" / "sample_data",
        base_dir / "static" / "css",
        base_dir / "static" / "js",
        base_dir / "templates"
    ]
    
    # 创建必要的目录
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    
    # 检查关键文件是否存在
    required_files = [
        "data/scenarios.json",
        "data/challenges.json", 
        "data/progress.json",
        "assets/sample_data/grades.txt",
        "templates/base.html",
        "static/css/main.css",
        "app.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = base_dir / file_path
        if not full_path.exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ 缺少关键文件：{', '.join(missing_files)}")
        return False
    
    print("✅ 数据文件检查完成")
    return True

def open_browser_delayed():
    """延迟打开浏览器"""
    time.sleep(3)  # 等待服务器启动
    try:
        webbrowser.open('http://localhost:5000')
        print("🌐 浏览器已自动打开")
    except Exception as e:
        print(f"⚠️ 自动打开浏览器失败：{e}")
        print("请手动访问：http://localhost:5000")

def start_flask_app():
    """启动Flask应用"""
    print("\n🚀 启动学习系统...")
    print("📡 服务器地址：http://localhost:5000")
    print("🎯 准备好开始你的Python学习之旅了吗？")
    print("\n" + "="*60)
    
    # 在后台线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
    browser_thread.start()
    
    try:
        # 启动Flask应用
        from app import app
        app.run(
            host='localhost',
            port=5000,
            debug=False,  # 生产模式，避免重载
            use_reloader=False  # 避免重载
        )
    except ImportError as e:
        print(f"❌ 导入app模块失败：{e}")
        return False
    except Exception as e:
        print(f"❌ 启动失败：{e}")
        return False
    
    return True

def show_usage_tips():
    """显示使用提示"""
    tips = """
💡 使用提示：
   • 系统将自动在浏览器中打开
   • 建议从"数据侦探"场景开始学习
   • 支持代码自动保存功能
   • 使用 Ctrl+Enter 快速运行代码
   • 随时可以查看提示和获得帮助
   
🎯 学习路径：
   1. 🔍 数据侦探 - 文件处理和数据分析
   2. 🤖 自动化助手 - 自动化任务（即将推出）
   3. 🌐 网络探险家 - Web交互（即将推出）
   
📚 遇到问题？
   • 查看挑战页面的提示系统
   • 每个挑战都有详细的解题指导
   • 代码执行错误会有清晰的错误说明
"""
    print(tips)

def main():
    """主函数"""
    print_banner()
    
    # 检查Python版本
    if not check_python_version():
        input("按回车键退出...")
        return 1
    
    # 检查并安装依赖
    if not check_and_install_dependencies():
        input("按回车键退出...")
        return 1
    
    # 初始化数据文件
    if not initialize_data_files():
        input("按回车键退出...")
        return 1
    
    # 显示使用提示
    show_usage_tips()
    
    # 等待用户确认
    print("🎮 准备启动学习系统...")
    input("按回车键开始你的Python学习之旅！")
    
    # 启动应用
    try:
        start_flask_app()
    except KeyboardInterrupt:
        print("\n\n👋 感谢使用Python学习冒险系统！")
        print("💖 继续努力学习，成为Python大师！")
        return 0
    except Exception as e:
        print(f"\n❌ 启动过程中发生错误：{e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    
    # 如果有错误，等待用户查看
    if exit_code != 0:
        input("按回车键退出...")
    
    sys.exit(exit_code)