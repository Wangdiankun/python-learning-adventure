#!/bin/bash

# Python学习冒险系统启动脚本

clear

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                    🐍 Python学习冒险系统                      ║"
echo "║                                                              ║"
echo "║              正在启动学习系统，请稍候...                       ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ 错误：未找到Python解释器"
        echo "请先安装Python 3.7或更高版本"
        exit 1
    else
        python start.py
    fi
else
    python3 start.py
fi

read -p "按回车键继续..."