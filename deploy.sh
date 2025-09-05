#!/bin/bash
# Python学习冒险系统 - 部署脚本

echo "🚀 Python学习冒险系统 - 部署脚本"
echo "=================================="

# 检查Python版本
echo "🔍 检查Python环境..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python3未安装，请先安装Python 3.7+"
    exit 1
fi

# 安装依赖
echo "📦 安装依赖包..."
python3 -m pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ 依赖安装失败"
    exit 1
fi

# 运行测试
echo "🧪 运行系统测试..."
python3 test_system.py
if [ $? -ne 0 ]; then
    echo "⚠️ 系统测试失败，但可以尝试继续运行"
fi

echo "✅ 部署完成！"
echo ""
echo "🎯 运行以下命令启动系统："
echo "   python3 start_fixed.py"
echo ""
echo "或者直接启动Flask应用："
echo "   python3 app.py"