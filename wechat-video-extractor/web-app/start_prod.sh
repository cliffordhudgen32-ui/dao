#!/bin/bash

# 生产环境启动脚本

set -e

echo ""
echo "  ╔══════════════════════════════════════════════════════════╗"
echo "  ║                                                          ║"
echo "  ║      微信视频号视频提取工具 - 生产环境                    ║"
echo "  ║                                                          ║"
echo "  ╚══════════════════════════════════════════════════════════╝"
echo ""

# 检查.env文件
if [ ! -f .env ]; then
    echo "未找到.env文件，从模板创建..."
    cp .env.example .env
    echo "请编辑.env文件配置服务器信息"
    exit 1
fi

# 加载环境变量
export $(cat .env | grep -v '^#' | xargs)

# 获取服务器IP
if [ -z "$SERVER_IP" ]; then
    SERVER_IP=$(hostname -I | awk '{print $1}')
fi

echo "服务器IP: ${SERVER_IP}"
echo "端口: ${PORT:-5000}"
echo ""

# 启动服务
echo "启动生产服务..."
docker-compose -f docker-compose.yml up -d --build

# 等待服务启动
echo "等待服务启动..."
sleep 5

# 检查服务状态
if docker-compose ps | grep -q "Up"; then
    echo ""
    echo "═══════════════════════════════════════════════════════════"
    echo "  服务启动成功！"
    echo "═══════════════════════════════════════════════════════════"
    echo ""
    echo "  访问地址: http://${SERVER_IP}:${PORT:-5000}"
    echo ""
    echo "  管理命令:"
    echo "  查看日志: docker-compose logs -f"
    echo "  停止服务: docker-compose down"
    echo "  重启服务: docker-compose restart"
    echo ""
else
    echo "服务启动失败，请检查日志"
    docker-compose logs
    exit 1
fi
