# ️ 服务器部署指南

本指南帮助你将微信视频号视频提取工具部署到云服务器。

##   快速部署（3步完成）

### 第一步：上传项目到服务器

```bash
# 在本地打包
cd wechat-video-extractor
tar -czf web-app.tar.gz web-app/

# 上传到服务器
scp web-app.tar.gz root@你的服务器IP:/opt/
```

### 第二步：登录服务器并部署

```bash
# 登录服务器
ssh root@你的服务器IP

# 解压项目
cd /opt
tar -xzf web-app.tar.gz
cd web-app

# 一键部署
chmod +x deploy.sh
sudo ./deploy.sh
```

### 第三步：访问服务

部署完成后，用浏览器访问：
```
http://你的服务器IP
```

---

##   部署方式对比

| 方式 | 难度 | 优点 | 缺点 |
|------|------|------|------|
| Docker部署 | ⭐ 简单 | 环境隔离、易于管理 | 需要安装Docker |
| 直接部署 | ⭐⭐ 中等 | 资源占用少 | 需要手动配置环境 |
| Systemd服务 | ⭐⭐⭐ 较难 | 开机自启、进程管理 | 配置复杂 |

---

##   系统要求

- **操作系统**: Ubuntu 20.04+ / CentOS 7+ / Debian 10+
- **内存**: 512MB+ (推荐1GB)
- **硬盘**: 10GB+ 可用空间
- **网络**: 公网IP或域名

---

##  ️ 前置准备

### 1. 安装Docker

```bash
# 一键安装Docker
curl -fsSL https://get.docker.com | sh

# 启动Docker
sudo systemctl start docker
sudo systemctl enable docker

# 将当前用户添加到docker组
sudo usermod -aG docker $USER
```

### 2. 安装Docker Compose

```bash
# 下载docker-compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# 添加执行权限
sudo chmod +x /usr/local/bin/docker-compose
```

### 3. 配置防火墙

```bash
# Ubuntu/Debian
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 5000/tcp
sudo ufw reload

# CentOS
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --reload
```

---

##   部署步骤详解

### 1. 上传项目

```bash
# 方式一：使用scp
scp -r web-app/ root@服务器IP:/opt/

# 方式二：使用rsync（支持断点续传）
rsync -avz --progress web-app/ root@服务器IP:/opt/web-app/
```

### 2. 配置环境变量

```bash
cd /opt/web-app

# 复制配置文件
cp .env.example .env

# 编辑配置
nano .env
```

修改以下配置：
```bash
# 安全密钥（随机生成）
SECRET_KEY=$(openssl rand -hex 32)

# 服务器IP
SERVER_IP=你的服务器IP

# 端口
PORT=5000
```

### 3. 启动服务

```bash
# 方式一：使用部署脚本
chmod +x deploy.sh
./deploy.sh

# 方式二：手动启动
docker-compose up -d --build
```

### 4. 验证部署

```bash
# 检查容器状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 测试访问
curl http://localhost:5000
```

---

##   配置HTTPS

### 使用Let's Encrypt免费证书

```bash
# 安装certbot
sudo apt install certbot

# 获取证书
sudo certbot certonly --standalone -d your-domain.com

# 创建SSL目录
mkdir -p ssl

# 复制证书
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ssl/cert.pem
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem ssl/key.pem

# 修改nginx.conf，取消HTTPS注释
nano nginx.conf

# 重启服务
docker-compose restart nginx
```

### 自动续期证书

```bash
# 添加定时任务
sudo crontab -e

# 添加以下行（每天中午12点检查并续期）
0 12 * * * /usr/bin/certbot renew --quiet && docker-compose -f /opt/web-app/docker-compose.yml restart nginx
```

---

##   常用管理命令

```bash
# 查看容器状态
docker-compose ps

# 查看实时日志
docker-compose logs -f

# 查看Web服务日志
docker-compose logs web

# 重启所有服务
docker-compose restart

# 停止所有服务
docker-compose down

# 重新构建并启动
docker-compose up -d --build

# 进入容器调试
docker exec -it wechat-video-extractor bash

# 查看资源使用
docker stats

# 清理未使用的镜像
docker image prune
```

---

##   数据备份

### 备份下载的视频

```bash
# 创建备份目录
mkdir -p /backup

# 备份视频文件
tar -czf /backup/videos_$(date +%Y%m%d).tar.gz /opt/web-app/downloads/

# 或使用rsync同步到其他服务器
rsync -avz /opt/web-app/downloads/ backup-server:/path/to/backup/
```

### 备份配置文件

```bash
tar -czf /backup/config_$(date +%Y%m%d).tar.gz \
    /opt/web-app/.env \
    /opt/web-app/docker-compose.yml \
    /opt/web-app/nginx.conf
```

---

## ❌ 故障排查

### 问题1: 容器无法启动

```bash
# 查看详细日志
docker-compose logs web

# 检查端口占用
netstat -tulpn | grep 5000

# 重新构建
docker-compose up -d --build
```

### 问题2: 无法从外部访问

```bash
# 检查防火墙状态
sudo ufw status

# 检查容器是否运行
docker-compose ps

# 测试本地访问
curl http://localhost:5000

# 检查云服务器安全组（阿里云/腾讯云控制台）
```

### 问题3: 下载视频失败

```bash
# 进入容器测试网络
docker exec -it wechat-video-extractor ping baidu.com

# 检查磁盘空间
df -h

# 检查下载目录权限
ls -la downloads/
```

### 问题4: 内存不足

```bash
# 查看资源使用
docker stats

# 调整worker数量（编辑gunicorn_config.py）
# workers = 2

# 重启服务
docker-compose restart
```

---

## ⚡ 性能优化

### 1. 调整Worker数量

编辑 `gunicorn_config.py`:
```python
# 根据服务器CPU核心数调整
workers = 4  # 或 CPU核心数 * 2 + 1
```

### 2. 配置Nginx缓存

编辑 `nginx.conf`:
```nginx
# 静态文件缓存
location /static/ {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

### 3. 启用Gzip压缩

在nginx.conf中添加：
```nginx
gzip on;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
gzip_min_length 1000;
```

---

##  ️ 安全建议

1. **修改默认端口**: 将5000改为其他端口
2. **启用HTTPS**: 使用SSL证书加密传输
3. **限制访问**: 配置IP白名单
4. **定期更新**: 保持Docker和系统更新
5. **监控日志**: 定期检查异常访问
6. **备份数据**: 定期备份视频和配置

---

##   卸载

```bash
cd /opt/web-app

# 停止并删除容器
docker-compose down -v

# 删除镜像
docker rmi wechat-video-extractor

# 删除项目文件
rm -rf /opt/web-app
```

---

##   获取帮助

- 查看详细日志: `docker-compose logs -f`
- 检查容器状态: `docker-compose ps`
- 测试本地访问: `curl http://localhost:5000`
- 查看资源使用: `docker stats`
