@echo off
chcp 65001 >nul
title 微信视频号视频提取工具

echo.
echo  ╔══════════════════════════════════════════════════════════╗
echo  ║                                                          ║
echo  ║        微信视频号视频提取工具                              ║
echo  ║                                                          ║
echo  ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

:menu
echo  ────────────────────────────────────────────────────────────
echo   1. 快速开始（交互式菜单）
echo   2. 下载单个视频
echo   3. 批量下载视频
echo   4. 启动图形界面
echo   5. 从剪贴板下载
echo   6. 查看使用帮助
echo   7. 退出
echo  ────────────────────────────────────────────────────────────
echo.

set /p choice=请选择操作 (1-7):

if "%choice%"=="1" goto quick_start
if "%choice%"=="2" goto single_download
if "%choice%"=="3" goto batch_download
if "%choice%"=="4" goto gui
if "%choice%"=="5" goto clipboard
if "%choice%"=="6" goto help
if "%choice%"=="7" goto exit

echo 无效的选择，请重新输入
echo.
goto menu

:quick_start
python quick_start.py
pause
goto menu

:single_download
echo.
set /p url=请输入视频号链接:
if "%url%"=="" (
    echo 链接不能为空！
    pause
    goto menu
)
python extractor.py "%url%"
pause
goto menu

:batch_download
echo.
set /p file=请输入链接文件路径:
if "%file%"=="" (
    echo 文件路径不能为空！
    pause
    goto menu
)
python batch_extractor.py -f "%file%"
pause
goto menu

:gui
python gui_extractor.py
goto menu

:clipboard
echo 正在从剪贴板读取链接...
python enhanced_extractor.py --clipboard
pause
goto menu

:help
python quick_start.py << EOF
4
EOF
pause
goto menu

:exit
echo 感谢使用，再见！
exit
