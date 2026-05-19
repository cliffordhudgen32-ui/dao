# 🍅 番茄钟 - Pomodoro Timer

一个功能完整的桌面番茄钟应用，使用 Python + tkinter 构建。

## 功能

| 模式 | 时间 |
|------|------|
| 专注 | 25 分钟 |
| 短休息 | 5 分钟 |
| 长休息 | 15 分钟 |

- 🔵 环形进度条可视化倒计时
- 🔄 每 4 个番茄钟自动切换长休息
- 📋 内置任务列表（添加 / 勾选 / 删除）
- 💾 数据自动保存
- 🔔 计时结束提示音 + 窗口闪烁
- ⌨️ 快捷键：`Space` 开始/暂停，`R` 重置，`Esc` 退出

## 使用方法

```bash
python pomodoro.py
```

### 依赖

- Python 3.6+
- tkinter（Python 内置）
- winsound（Windows 内置）

## 截图

（运行 `python pomodoro.py` 即可体验）

## 数据文件

番茄钟计数和任务列表保存在 `.pomodoro_data.json`（已加入 `.gitignore`，不上传到仓库）。
