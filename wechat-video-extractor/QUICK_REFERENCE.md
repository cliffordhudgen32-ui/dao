# 微信视频号视频提取工具 - 快速参考卡

## 30秒快速开始

```bash
# 1. 安装依赖
pip install requests beautifulsoup4 lxml

# 2. 下载视频
python extractor.py "视频号链接"
```

## 常用命令速查

### 下载单个视频
```bash
python extractor.py "weixin://channels/video/xxxxxx"
python extractor.py "https://channels.weixin.qq.com/web/pages/feed/xxxxxx"
```

### 批量下载
```bash
# 准备 urls.txt 文件，每行一个链接
python batch_extractor.py -f urls.txt
```

### 从剪贴板下载
```bash
python enhanced_extractor.py --clipboard
```

### 启动图形界面
```bash
python gui_extractor.py
```

### 交互式菜单
```bash
python quick_start.py
```

## 链接格式

| 格式 | 示例 |
|------|------|
| 微信协议 | `weixin://channels/video/abc123` |
| HTTPS | `https://channels.weixin.qq.com/web/pages/feed/abc123` |
| 带参数 | `?feed_id=abc123` |

## 输出文件

```
downloads/
├── 视频标题_时间戳1.mp4
├── 视频标题_时间戳2.mp4
└── ...
```

## 故障排除

| 问题 | 解决方案 |
|------|----------|
| 无法解析链接 | 检查链接格式是否正确 |
| 无法获取下载地址 | 视频可能设置了访问权限 |
| 下载失败 | 检查网络连接，稍后重试 |
| 视频无法播放 | 使用 ffmpeg 转码 |

## 获取帮助

```bash
# 查看完整帮助
python extractor.py --help

# 运行测试
python test_tool.py

# 查看详细文档
cat USAGE_GUIDE.md
```
