@echo off
echo ========================================
echo 微信视频号视频提取工具 - 安装脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 安装Python依赖...
pip install -r requirements.txt

echo.
echo [2/3] 验证安装...
python -c "import requests, bs4, lxml; print('依赖安装成功!')"

echo.
echo [3/3] 创建快捷方式...
echo @echo off > 启动GUI.bat
echo cd /d "%~dp0" >> 启动GUI.bat
echo python gui_extractor.py >> 启动GUI.bat
echo pause >> 启动GUI.bat

echo.
echo ========================================
echo 安装完成!
echo ========================================
echo.
echo 使用方法:
echo   1. 命令行版本: python extractor.py "链接"
echo   2. 批量下载: python batch_extractor.py -f urls.txt
echo   3. 图形界面: 双击 "启动GUI.bat"
echo.
pause
