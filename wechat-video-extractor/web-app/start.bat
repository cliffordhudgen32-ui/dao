@echo off
chcp 65001 >nul
title 微信视频号提取工具 - Web服务

echo.
echo  ╔══════════════════════════════════════════════════════════╗
echo  ║                                                          ║
echo  ║      微信视频号视频提取工具 - Web服务                     ║
echo  ║                                                          ║
echo  ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 安装依赖
echo [1/2] 检查依赖...
pip install -r requirements.txt -q

REM 启动服务
echo [2/2] 启动服务...
echo.
echo  ──────────────────────────────────────────────────────────
echo   服务启动后，请用手机浏览器访问下方地址
echo   确保手机和电脑在同一WiFi网络下！
echo  ──────────────────────────────────────────────────────────
echo.

python server.py

pause
