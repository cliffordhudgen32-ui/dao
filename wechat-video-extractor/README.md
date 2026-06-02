# 微信视频号视频提取工具

一个用于从微信视频号分享链接下载视频的Python命令行工具。

## 功能特点

- 支持多种视频号链接格式
- 自动解析视频页面获取真实下载地址
- 支持批量下载
- 显示下载进度
- 自动清理文件名中的非法字符

## 支持的链接格式

```
weixin://channels/video/xxxxxx
https://channels.weixin.qq.com/web/pages/feed/xxxxxx
https://channels.weixin.qq.com/web/pages/feed?feed_id=xxxxxx
```

## 安装

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

或手动安装：

```bash
pip install requests beautifulsoup4 lxml
```

### 2. 验证安装

```bash
python extractor.py --help
```

## 使用方法

### 基本用法

```bash
python extractor.py "分享链接"
```

### 指定保存目录

```bash
python extractor.py -o my_videos "分享链接"
```

### 从HTML内容提取

如果你复制了包含视频号链接的网页内容：

```bash
python extractor.py --html "HTML内容"
```

## 使用示例

```bash
# 下载单个视频
python extractor.py "https://channels.weixin.qq.com/web/pages/feed/xxxxxx"

# 保存到指定目录
python extractor.py -o D:\Videos "weixin://channels/video/xxxxxx"

# 从剪贴板内容提取 (Windows)
python extractor.py "$(cat)"
```

## 输出说明

工具会在指定目录（默认为 `downloads`）中生成以下文件：

- `视频标题_时间戳.mp4` - 下载的视频文件

## 常见问题

### Q: 提示"无法获取视频下载地址"

**可能原因：**
1. 视频号链接已失效
2. 视频设置了仅粉丝可见
3. 视频号更新了反爬机制

**解决方法：**
1. 确保链接是最新的
2. 尝试在微信中打开链接确认视频可访问
3. 更新工具到最新版本

### Q: 下载的视频无法播放

**可能原因：**
1. 下载不完整
2. 视频格式特殊

**解决方法：**
1. 重新下载
2. 使用 FFmpeg 转换格式：
   ```bash
   ffmpeg -i input.mp4 -c copy output.mp4
   ```

### Q: 提示依赖缺失

运行以下命令安装所有依赖：

```bash
pip install requests beautifulsoup4 lxml
```

## 技术说明

### 工作原理

1. **解析链接** - 从分享链接中提取视频ID
2. **获取页面** - 访问视频号网页版页面
3. **提取地址** - 从页面HTML和JavaScript中解析真实视频URL
4. **下载视频** - 流式下载视频到本地

### 限制

- 仅支持公开可见的视频
- 部分视频可能需要微信登录才能访问
- 视频号反爬机制可能导致某些视频无法提取

## 开发计划

- [ ] 支持批量下载
- [ ] 支持提取视频元数据（标题、描述、点赞数等）
- [ ] 支持下载视频封面图
- [ ] 添加代理支持
- [ ] 支持提取评论内容

## 许可证

MIT License

## 免责声明

本工具仅供学习和研究使用。请遵守相关法律法规和平台服务条款。用户需自行承担使用本工具所产生的一切责任。
