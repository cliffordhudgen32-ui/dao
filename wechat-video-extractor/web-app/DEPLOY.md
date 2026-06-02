# 服务器部署指南

本指南帮助你将微信视频号视频提取工具部署到云服务器。

## 前置要求

- Linux云服务器（Ubuntu 20.04+ / CentOS 7+ / Debian 10+）
- SSH访问权限
- 域名（可选，用于HTTPS）

## 快速部署（5分钟）

### 第一步：上传项目到服务器

```bash
# 在本地打包项目
cd wechat-video-extractor
tar -czf web-app.tar.gz web-app/

# 上传到服务器（替换为你的服务器信息）
scp web-app.tar.gz root@your-server-ip:/opt/
```

### 第二步：登录服务器

```bash
ssh root@your-server-ip
```

### 第三步：解压并部署

```bash
# 解压项目
cd /opt
tar -xzf web-app.tar.gz
cd web-app

# 运行部署脚本
chmod +x deploy.sh
sudo ./deploy.sh
```

部署完成后，访问 `http://your-server-ip` 即可使用！

---

## 详细部署步骤

### 1. 安装Docker

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# CentOS
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install -y docker-ce docker-ce-cli containerd.io
sudo systemctl start docker
sudo systemctl enable docker

# 安装docker-compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 配置防火墙

```bash
# Ubuntu/Debian (ufw)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 5000/tcp
sudo ufw reload

# CentOS (firewalld)
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload
```

### 3. 配置环境变量

```bash
# 复制配置文件
cp .env.example .env

# 编辑配置
nano .env
```

修改以下配置：
- `SECRET_KEY`: 随机生成的安全密钥
- `SERVER_IP`: 你的服务器IP或域名

### 4. 启动服务

```bash
# 构建并启动
docker-compose up -d --build

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

---

## HTTPS配置

### 使用Let's Encrypt免费证书

```bash
# 安装certbot
sudo apt install certbot

# 获取证书（替换为你的域名）
sudo certbot certonly --standalone -d your-domain.com

# 复制证书
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ./ssl/cert.pem
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem ./ssl/key.pem

# 取消nginx.conf中的HTTPS注释
# 重启服务
docker-compose restart nginx
```

### 自动续期

```bash
# 添加定时任务
sudo crontab -e
# 添加以下行
0 12 * * * /usr/bin/certbot renew --quiet && docker-compose -f /opt/web-app/docker-compose.yml restart nginx
```

---

## 常用管理命令

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 更新代码后重新部署
docker-compose up -d --build

# 进入容器调试
docker exec -it wechat-video-extractor bash

# 查看容器资源使用
docker stats
```

---

## 数据备份

### 备份下载的视频

```bash
# 备份到本地
tar -czf backup_$(date +%Y%m%d).tar.gz downloads/

# 或同步到其他存储
rsync -avz downloads/ backup-server:/path/to/backup/
```

### 备份配置

```bash
tar -czf config_backup_$(date +%Y%m%d).tar.gz .env docker-compose.yml nginx.conf
```

---

## 故障排查

### 问题1: 容器无法启动

```bash
# 查看详细日志
docker-compose logs web

# 检查端口占用
netstat -tulpn | grep 5000
```

### 问题2: 无法访问

```bash
# 检查防火墙
sudo ufw status

# 检查容器状态
docker-compose ps

# 测试本地访问
curl http://localhost:5000
```

### 问题3: 下载失败

```bash
# 检查容器网络
docker exec -it wechat-video-extractor ping baidu.com

# 检查磁盘空间
df -h
```

---

## 性能优化

### 1. 调整Worker数量

编辑 `gunicorn_config.py`:
```python
workers = CPU核心数 * 2 + 1
```

### 2. 配置Nginx缓存

编辑 `nginx.conf`:
```nginx
location /static/ {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

### 3. 使用Redis缓存（可选）

```bash
# 添加Redis服务
services:
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

---

## 安全建议

1. **修改默认端口**: 将5000改为其他端口
2. **启用HTTPS**: 使用SSL证书加密传输
3. **限制访问**: 配置IP白名单
4. **定期更新**: 保持Docker和系统更新
5. **监控日志**: 定期检查异常访问

---

## 卸载

```bash
# 停止并删除容器
docker-compose down -v

# 删除镜像
docker rmi wechat-video-extractor

# 删除项目文件
rm -rf /opt/web-app
```
