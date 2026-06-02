# 微信视频号视频提取工具 - 使用指南

## 快速开始

### 1. 安装依赖

```bash
# 进入工具目录
cd wechat-video-extractor

# 安装依赖
pip install -r requirements.txt
```

或运行安装脚本（Windows）：
```bash
install.bat
```

### 2. 获取视频号链接

#### 方法一：从微信分享获取
1. 在微信中打开视频号视频
2. 点击右上角 `...` 菜单
3. 选择 `复制链接`
4. 粘贴到工具中

#### 方法二：从网页获取
1. 在电脑浏览器中打开视频号网页版
2. 从地址栏复制链接

### 3. 下载视频

#### 单个视频下载

```bash
python extractor.py "weixin://channels/video/xxxxxx"
```

或

```bash
python extractor.py "https://channels.weixin.qq.com/web/pages/feed/xxxxxx"
```

#### 批量下载

```bash
python batch_extractor.py -f urls.txt
```

## 详细使用说明

### 命令行版本 (extractor.py)

```bash
# 基本用法
python extractor.py "链接"

# 指定保存目录
python extractor.py -o D:\MyVideos "链接"

# 从HTML内容提取
python extractor.py --html "<html>...</html>"
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `url` | 视频号链接或包含链接的文本 | 必填 |
| `-o, --output` | 视频保存目录 | `downloads` |
| `--html` | 将输入视为HTML内容 | `false` |

### 批量下载版本 (batch_extractor.py)

```bash
# 从文件批量下载
python batch_extractor.py -f urls.txt

# 从文本提取
python batch_extractor.py -t "链接1\n链接2"

# 管道输入
cat urls.txt | python batch_extractor.py

# 自定义设置
python batch_extractor.py -f urls.txt -o videos --delay 3
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-f, --file` | 包含链接的文件 | - |
| `-t, --text` | 包含链接的文本 | - |
| `-o, --output` | 保存目录 | `downloads` |
| `--delay` | 下载间隔(秒) | `2` |

### 图形界面版本 (gui_extractor.py)

```bash
python gui_extractor.py
```

或双击 `启动GUI.bat`（需先运行安装脚本）

## 链接格式说明

工具支持以下格式的视频号链接：

### 格式1: 微信协议链接
```
weixin://channels/video/xxxxxxxxxxxxxxxxxxxxxxxx
```

### 格式2: HTTPS链接
```
https://channels.weixin.qq.com/web/pages/feed/xxxxxxxxxxxxxxxxxxxxxxxx
```

### 格式3: 带参数的链接
```
https://channels.weixin.qq.com/web/pages/feed?feed_id=xxxxxxxxxxxxxxxxxxxxxxxx
```

## 高级用法

### 从微信聊天记录提取

1. 在电脑版微信中打开聊天窗口
2. 复制包含视频号链接的消息
3. 粘贴到工具中：

```bash
python extractor.py --html "粘贴的内容"
```

### 使用剪贴板 (Windows)

```bash
# 使用PowerShell
python extractor.py "$(Get-Clipboard)"
```

### 定时下载

创建批处理文件 `auto_download.bat`：

```batch
@echo off
cd /d "%~dp0"
python batch_extractor.py -f urls.txt -o downloads
```

然后使用Windows任务计划程序定时执行。

## 常见问题

### Q1: 提示"无法从链接中解析出视频ID"

**原因：** 链接格式不正确或已损坏

**解决：**
- 确保链接完整复制
- 检查链接是否包含完整的视频ID
- 尝试在微信中重新打开链接并复制

### Q2: 提示"无法获取视频下载地址"

**原因：**
- 视频设置了访问权限（仅粉丝可见等）
- 视频号更新了反爬机制
- 网络连接问题

**解决：**
- 确保视频是公开可见的
- 检查网络连接
- 尝试使用代理

### Q3: 下载的视频无法播放

**原因：** 下载不完整或格式问题

**解决：**
```bash
# 使用ffmpeg转码
ffmpeg -i input.mp4 -c copy output.mp4

# 或重新下载
python extractor.py "链接"
```

### Q4: 批量下载时被限流

**原因：** 请求过于频繁

**解决：** 增加下载间隔
```bash
python batch_extractor.py -f urls.txt --delay 5
```

### Q5: 如何下载高清视频？

**说明：** 工具会自动下载可用的最高画质。如果视频号提供多种画质，可以修改 `extractor.py` 中的URL提取逻辑。

## 技术支持

如遇到问题，请检查：

1. Python版本 >= 3.8
2. 依赖是否正确安装
3. 网络连接是否正常
4. 链接是否有效

## 更新日志

### v1.0.0 (2024)
- 初始版本
- 支持单个视频下载
- 支持批量下载
- 图形界面版本
