#!/bin/bash

# 健康检查脚本

echo "═══════════════════════════════════════════════════════════"
echo "  微信视频号视频提取工具 - 健康检查"
echo "═══════════════════════════════════════════════════════════"
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 检查Docker
echo -n "Docker状态: "
if command -v docker &> /dev/null; then
    if docker info &> /dev/null; then
        echo -e "${GREEN}正常${NC}"
    else
        echo -e "${RED}未运行${NC}"
    fi
else
    echo -e "${RED}未安装${NC}"
fi

# 检查Docker Compose
echo -n "Docker Compose: "
if command -v docker-compose &> /dev/null || docker compose version &> /dev/null; then
    echo -e "${GREEN}已安装${NC}"
else
    echo -e "${RED}未安装${NC}"
fi

# 检查容器状态
echo -n "容器状态: "
if docker-compose ps 2>/dev/null | grep -q "Up"; then
    echo -e "${GREEN}运行中${NC}"
else
    echo -e "${RED}未运行${NC}"
fi

# 检查端口
echo -n "端口5000: "
if netstat -tulpn 2>/dev/null | grep -q ":5000"; then
    echo -e "${GREEN}已监听${NC}"
else
    echo -e "${YELLOW}未监听${NC}"
fi

# 检查HTTP访问
echo -n "HTTP访问: "
if curl -s -o /dev/null -w "%{http_code}" http://localhost:5000 | grep -q "200"; then
    echo -e "${GREEN}正常${NC}"
else
    echo -e "${RED}无法访问${NC}"
fi

# 检查磁盘空间
echo -n "磁盘空间: "
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -lt 80 ]; then
    echo -e "${GREEN}充足 (${DISK_USAGE}%已用)${NC}"
else
    echo -e "${YELLOW}不足 (${DISK_USAGE}%已用)${NC}"
fi

# 检查内存
echo -n "内存使用: "
FREE_MEM=$(free -m | awk 'NR==2 {print $4}')
if [ "$FREE_MEM" -gt 100 ]; then
    echo -e "${GREEN}充足 (${FREE_MEM}MB空闲)${NC}"
else
    echo -e "${YELLOW}不足 (${FREE_MEM}MB空闲)${NC}"
fi

echo ""
echo "═══════════════════════════════════════════════════════════"
echo ""
