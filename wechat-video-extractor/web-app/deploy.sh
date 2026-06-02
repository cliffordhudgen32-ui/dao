#!/bin/bash

# 微信视频号视频提取工具 - 部署脚本
# 适用于Linux云服务器

set -e

echo ""
echo "  ╔══════════════════════════════════════════════════════════╗"
echo "  ║                                                          ║"
echo "  ║      微信视频号视频提取工具 - 服务器部署                  ║"
echo "  ║                                                          ║"
echo "  ╚══════════════════════════════════════════════════════════╝"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    echo -e "${YELLOW}警告: 建议使用root用户运行此脚本${NC}"
fi

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: 未检测到Docker，请先安装Docker${NC}"
    echo "安装命令: curl -fsSL https://get.docker.com | sh"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo -e "${YELLOW}警告: 未检测到docker-compose，尝试使用docker compose...${NC}"
    COMPOSE_CMD="docker compose"
else
    COMPOSE_CMD="docker-compose"
fi

# 获取服务器IP
SERVER_IP=$(hostname -I | awk '{print $1}')
echo -e "${GREEN}检测到服务器IP: ${SERVER_IP}${NC}"

# 创建.env文件
echo ""
echo "创建环境配置文件..."
if [ ! -f .env ]; then
    SECRET_KEY=$(openssl rand -hex 32)
    cat > .env << EOF
# 环境配置
FLASK_ENV=production
SECRET_KEY=${SECRET_KEY}
SERVER_IP=${SERVER_IP}
EOF
    echo -e "${GREEN}.env文件已创建${NC}"
else
    echo -e "${YELLOW}.env文件已存在，跳过创建${NC}"
fi

# 创建下载目录
mkdir -p downloads
chmod 777 downloads

# 停止旧容器
echo ""
echo "停止旧容器..."
$COMPOSE_CMD down 2>/dev/null || true

# 构建并启动
echo ""
echo "构建Docker镜像..."
$COMPOSE_CMD build --no-cache

echo ""
echo "启动服务..."
$COMPOSE_CMD up -d

# 等待服务启动
echo ""
echo "等待服务启动..."
sleep 10

# 检查服务状态
if $COMPOSE_CMD ps | grep -q "Up"; then
    echo ""
    echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}  部署成功！${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "  访问地址:"
    echo -e "  ${GREEN}http://${SERVER_IP}:5000${NC}"
    echo ""
    echo -e "  如果使用Nginx:"
    echo -e "  ${GREEN}http://${SERVER_IP}${NC}"
    echo ""
    echo -e "  管理命令:"
    echo -e "  查看日志: ${YELLOW}${COMPOSE_CMD} logs -f${NC}"
    echo -e "  停止服务: ${YELLOW}${COMPOSE_CMD} down${NC}"
    echo -e "  重启服务: ${YELLOW}${COMPOSE_CMD} restart${NC}"
    echo -e "  查看状态: ${YELLOW}${COMPOSE_CMD} ps${NC}"
    echo ""
    echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
else
    echo ""
    echo -e "${RED}部署可能遇到问题，请检查日志:${NC}"
    echo -e "${YELLOW}${COMPOSE_CMD} logs${NC}"
    exit 1
fi
