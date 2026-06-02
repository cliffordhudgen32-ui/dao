# 微信视频号视频提取工具

一个用于从微信视频号分享链接下载视频的Python工具集。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20MacOS-lightgrey.svg)

## 功能特点

-   **多种链接格式支持** - 支持 weixin://、https:// 等多种链接格式
-   **批量下载** - 支持从文件批量下载多个视频
-   **图形界面** - 提供易用的GUI界面
-   **自动重试** - 下载失败自动重试
-   **进度显示** - 实时显示下载进度
-   **智能命名** - 自动清理文件名中的非法字符

## 快速开始

### 方式一：一键安装（Windows）

```bash
# 双击运行安装脚本
install.bat
```

### 方式二：手动安装

```bash
# 1. 进入工具目录
cd wechat-video-extractor

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行工具
python quick_start.py
```

## 使用方法

### 启动交互式菜单

```bash
python quick_start.py
```

### 单个视频下载

```bash
python extractor.py "weixin://channels/video/xxxxxx"
```

或

```bash
python extractor.py "https://channels.weixin.qq.com/web/pages/feed/xxxxxx"
```

### 批量下载

```bash
# 准备链接文件 urls.txt，每行一个链接
python batch_extractor.py -f urls.txt
```

### 图形界面

```bash
python gui_extractor.py
```

## 获取视频号链接

### 方法一：从微信分享获取

1. 在微信中打开视频号视频
2. 点击右上角 `...` 菜单
3. 选择 `复制链接`
4. 粘贴到工具中

### 方法二：从网页获取

1. 在电脑浏览器中打开视频号网页版
2. 从地址栏复制链接

## 支持的链接格式

```
# 微信协议链接
weixin://channels/video/xxxxxxxxxxxxxxxxxxxxxxxx

# HTTPS链接
https://channels.weixin.qq.com/web/pages/feed/xxxxxxxxxxxxxxxxxxxxxxxx

# 带参数的链接
https://channels.weixin.qq.com/web/pages/feed?feed_id=xxxxxxxxxxxxxxxxxxxxxxxx
```

## 项目结构

```
wechat-video-extractor/
├── extractor.py          # 核心提取模块
├── batch_extractor.py    # 批量下载模块
├── gui_extractor.py      # 图形界面
├── quick_start.py        # 快速开始脚本
├── requirements.txt      # Python依赖
├── install.bat           # Windows安装脚本
├── example_urls.txt      # 示例链接文件
├── README.md             # 英文说明
├── README_CN.md          # 中文说明（本文件）
├── USAGE_GUIDE.md        # 详细使用指南
└── downloads/            # 视频下载目录
```

## 常见问题

### Q: 提示"无法获取视频下载地址"

**可能原因：**
- 视频号链接已失效
- 视频设置了仅粉丝可见
- 视频号更新了反爬机制

**解决方法：**
1. 确保链接是最新的
2. 尝试在微信中打开链接确认视频可访问
3. 更新工具到最新版本

### Q: 下载的视频无法播放

**解决方法：**
```bash
# 使用ffmpeg转码
ffmpeg -i input.mp4 -c copy output.mp4
```

### Q: 批量下载时被限流

**解决方法：** 增加下载间隔
```bash
python batch_extractor.py -f urls.txt --delay 5
```

## 技术说明

### 工作原理

1. **解析链接** - 从分享链接中提取视频ID
2. **获取页面** - 访问视频号网页版页面
3. **提取地址** - 从页面HTML和JavaScript中解析真实视频URL
4. **下载视频** - 流式下载视频到本地

### 依赖库

- `requests` - HTTP请求库
- `beautifulsoup4` - HTML解析库
- `lxml` - XML/HTML解析器

## 开发计划

- [ ] 支持代理下载
- [ ] 支持下载视频封面
- [ ] 支持提取视频元数据
- [ ] 支持下载直播回放
- [ ] 支持多线程并发下载

## 许可证

MIT License

## 免责声明

本工具仅供学习和研究使用。请遵守相关法律法规和平台服务条款。用户需自行承担使用本工具所产生的一切责任。

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题或建议，请通过GitHub Issues反馈。
