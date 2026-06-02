#   快速开始

## 手机使用（推荐）

### 1. 启动服务（在电脑上）

```bash
# 进入Web应用目录
cd wechat-video-extractor/web-app

# Windows: 双击 start.bat
# Linux/Mac: ./start.sh
```

### 2. 手机访问

- 确保手机和电脑连接同一WiFi
- 扫描终端中的二维码，或手动输入显示的地址

### 3. 下载视频

1. 复制微信视频号链接
2. 粘贴到网页中
3. 点击「解析视频」→「下载视频」

---

## 电脑使用

### 命令行版本

```bash
# 安装依赖
pip install -r requirements.txt

# 下载单个视频
python extractor.py "视频号链接"

# 批量下载
python batch_extractor.py -f urls.txt
```

### 图形界面版本

```bash
python gui_extractor.py
```

### 交互式菜单

```bash
python quick_start.py
```

---

## 详细文档

| 文档 | 说明 |
|------|------|
| [手机使用指南](MOBILE_USAGE.md) | 安卓手机使用说明 |
| [Web应用说明](web-app/README.md) | Web应用详细文档 |
| [使用指南](USAGE_GUIDE.md) | 完整使用指南 |
| [安装指南](INSTALL.md) | 安装步骤说明 |

---

## 需要帮助？

查看 [FAQ文档](USAGE_GUIDE.md#常见问题) 或提交 Issue。
