#!/bin/bash

echo ""
echo "  ╔══════════════════════════════════════════════════════════╗"
echo "  ║                                                          ║"
echo "  ║      微信视频号视频提取工具 - Web服务                     ║"
echo "  ║                                                          ║"
echo "  ╚══════════════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3，请先安装"
    exit 1
fi

# 安装依赖
echo "[1/2] 检查依赖..."
pip3 install -r requirements.txt -q

# 启动服务
echo "[2/2] 启动服务..."
echo ""
echo "  ──────────────────────────────────────────────────────────"
echo "   服务启动后，请用手机浏览器访问下方地址"
echo "   确保手机和电脑在同一WiFi网络下！"
echo "  ──────────────────────────────────────────────────────────"
echo ""

python3 server.py
