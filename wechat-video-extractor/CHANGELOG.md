# 更新日志

## v1.0.0 (2024-05-30)

### 新增功能

-   **核心提取器** (`extractor.py`)
  - 支持多种视频号链接格式
  - 自动解析视频页面获取真实下载地址
  - 流式下载显示进度
  - 智能文件名清理

-   **批量下载** (`batch_extractor.py`)
  - 从文件批量读取链接
  - 从文本内容提取链接
  - 管道输入支持
  - 可配置下载间隔

-   **图形界面** (`gui_extractor.py`)
  - 直观的GUI界面
  - 支持多行链接输入
  - 实时进度显示
  - 一键打开输出目录

-   **增强版** (`enhanced_extractor.py`)
  - 剪贴板自动读取
  - 下载历史记录
  - 重复下载检测
  - 下载统计功能

-   **快速开始** (`quick_start.py`)
  - 交互式菜单
  - 自动环境检测
  - 依赖自动安装

### 支持的链接格式

- `weixin://channels/video/xxxxxx`
- `https://channels.weixin.qq.com/web/pages/feed/xxxxxx`
- `https://channels.weixin.qq.com/web/pages/feed?feed_id=xxxxxx`

### 工具文件

- `install.bat` - Windows安装脚本
- `start.bat` - Windows启动脚本
- `test_tool.py` - 功能测试脚本
- `example_urls.txt` - 示例链接文件

### 文档

- `README.md` - 英文说明
- `README_CN.md` - 中文说明
- `USAGE_GUIDE.md` - 详细使用指南
- `INSTALL.md` - 安装指南
- `CHANGELOG.md` - 更新日志

## 未来计划

### v1.1.0 (计划中)

- [ ] 支持代理下载
- [ ] 支持下载视频封面图
- [ ] 支持提取视频元数据（点赞数、评论等）
- [ ] 支持多线程并发下载

### v1.2.0 (计划中)

- [ ] 支持下载直播回放
- [ ] 支持下载合集视频
- [ ] 支持视频转码功能
- [ ] 支持下载历史管理界面

### v2.0.0 (远期)

- [ ] Web在线版本
- [ ] 浏览器插件版本
- [ ] 移动端APP
