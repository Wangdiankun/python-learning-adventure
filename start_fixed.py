#!/usr/bin/env python3
"""
Python学习冒险系统 - 修复版启动脚本
"""

import sys
import subprocess
import webbrowser
import threading
import time
from pathlib import Path

def print_banner():
    """显示启动横幅"""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                    🐍 Python学习冒险系统                      ║")
    print("║                                                              ║")
    print("║  通过实战场景掌握Python编程，从小白到高手的进阶之路            ║")
    print("║                                                              ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()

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

def check_dependencies():
    """检查项目依赖"""
    print("\n📦 检查项目依赖...")
    
    try:
        import flask
        import flask_cors
        print("✅ 核心依赖已安装")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("正在尝试安装...")
        
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "flask", "flask-cors"
            ], check=True, capture_output=True, text=True)
            print("✅ 依赖安装完成")
            return True
        except subprocess.CalledProcessError:
            print("❌ 依赖安装失败")
            return False

def check_files():
    """检查必要文件"""
    print("\n📁 检查项目文件...")
    
    base_dir = Path(__file__).parent
    required_files = ["app.py", "config.py"]
    
    missing_files = []
    for file_name in required_files:
        if not (base_dir / file_name).exists():
            missing_files.append(file_name)
    
    if missing_files:
        print(f"❌ 缺少文件：{', '.join(missing_files)}")
        return False
    
    print("✅ 项目文件检查完成")
    return True

def open_browser():
    """延迟打开浏览器"""
    time.sleep(2)
    try:
        webbrowser.open('http://localhost:5000')
        print("🌐 浏览器已自动打开")
    except Exception as e:
        print(f"⚠️ 无法打开浏览器，请手动访问: http://localhost:5000")

def start_server():
    """启动服务器"""
    print("\n🚀 启动学习系统...")
    print("📡 服务器地址：http://localhost:5000")
    print("🎯 系统启动中，浏览器将自动打开...")
    print("\n" + "="*60)
    
    # 后台打开浏览器
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    try:
        # 导入并启动Flask应用
        from app import app
        app.run(
            host='localhost',
            port=5000,
            debug=False,
            use_reloader=False,
            threaded=True
        )
    except ImportError as e:
        print(f"❌ 无法启动应用: {e}")
        return False
    except KeyboardInterrupt:
        print("\n👋 系统已停止运行")
        return True
    except Exception as e:
        print(f"❌ 启动错误: {e}")
        return False

def show_help():
    """显示帮助信息"""
    print("\n💡 使用提示：")
    print("   • 建议从'数据侦探'场景开始学习")
    print("   • 使用 Ctrl+Enter 快速运行代码")
    print("   • 代码会自动保存到本地")
    print("   • 遇到困难时查看提示系统")
    print()
    print("🎯 学习路径：")
    print("   1. 🔍 数据侦探 - 文件处理和数据分析")
    print("   2. 🤖 自动化助手 - 自动化任务（开发中）")
    print("   3. 🌐 网络探险家 - Web交互（开发中）")
    print()

def main():
    """主函数"""
    print_banner()
    
    # 检查系统要求
    if not check_python_version():
        return 1
    
    if not check_dependencies():
        return 1
        
    if not check_files():
        return 1
    
    show_help()
    
    print("🎮 准备启动学习系统！")
    print("按 Ctrl+C 可随时停止系统")
    print()
    
    # 启动服务器
    if start_server():
        return 0
    else:
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n👋 感谢使用Python学习冒险系统！")
        sys.exit(0)