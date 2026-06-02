# 微信视频号视频提取工具 - 安装指南

## 系统要求

- Python 3.8 或更高版本
- Windows 10/11、Linux 或 macOS

## 安装步骤

### 方法一：一键安装（推荐）

#### Windows 用户

1. 下载或克隆本项目到本地
2. 双击运行 `install.bat`
3. 等待安装完成

#### Linux/macOS 用户

```bash
# 进入项目目录
cd wechat-video-extractor

# 运行安装脚本
chmod +x install.sh
./install.sh
```

### 方法二：手动安装

#### 1. 安装 Python

如果尚未安装 Python，请从官网下载：
- https://www.python.org/downloads/

安装时请勾选 "Add Python to PATH"

#### 2. 安装依赖

```bash
# 进入项目目录
cd wechat-video-extractor

# 安装依赖
pip install -r requirements.txt
```

或手动安装：

```bash
pip install requests beautifulsoup4 lxml
```

#### 3. 验证安装

```bash
python test_tool.py
```

如果所有测试通过，说明安装成功。

## 使用方法

### 方式一：交互式菜单

```bash
python quick_start.py
```

### 方式二：图形界面

```bash
python gui_extractor.py
```

或双击 `start.bat` 选择图形界面选项。

### 方式三：命令行

```bash
# 下载单个视频
python extractor.py "视频号链接"

# 批量下载
python batch_extractor.py -f urls.txt
```

## 常见安装问题

### 问题1: pip命令 not found

**解决方法：**
```bash
# 使用python -m pip
python -m pip install -r requirements.txt

# 或升级pip
python -m pip install --upgrade pip
```

### 问题2: 安装速度慢

**解决方法：** 使用国内镜像源
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题3: 权限错误

**解决方法：**
```bash
# Windows: 以管理员身份运行CMD
# Linux/macOS: 使用sudo
sudo pip install -r requirements.txt
```

### 问题4: lxml安装失败

**解决方法：**
```bash
# Windows: 安装Visual C++ Build Tools
# Linux: 安装开发包
sudo apt-get install python3-lxml

# macOS:
xcode-select --install
```

## 验证安装

运行测试脚本：

```bash
python test_tool.py
```

预期输出：
```
测试依赖库
==================================================
  [OK] requests
  [OK] beautifulsoup4
  [OK] lxml
```

## 下一步

安装完成后，请查看 `USAGE_GUIDE.md` 了解详细使用方法。
