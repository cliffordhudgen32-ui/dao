#!/usr/bin/env python3
"""
微信视频号视频提取工具 - 快速开始脚本
自动检测环境并引导用户使用
"""

import os
import sys
import subprocess


def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version < (3, 8):
        print(f"[错误] Python版本过低: {version.major}.{version.minor}")
        print("请安装Python 3.8或更高版本")
        print("下载地址: https://www.python.org/downloads/")
        return False
    return True


def check_dependencies():
    """检查依赖是否安装"""
    missing = []
    try:
        import requests
    except ImportError:
        missing.append("requests")

    try:
        import bs4
    except ImportError:
        missing.append("beautifulsoup4")

    try:
        import lxml
    except ImportError:
        missing.append("lxml")

    if missing:
        print(f"[提示] 缺少以下依赖: {', '.join(missing)}")
        print("正在安装依赖...")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install"] + missing,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print("[完成] 依赖安装成功!")
            return True
        except subprocess.CalledProcessError:
            print("[错误] 依赖安装失败，请手动运行:")
            print("pip install requests beautifulsoup4 lxml")
            return False
    return True


def show_menu():
    """显示主菜单"""
    print("\n" + "=" * 50)
    print("    微信视频号视频提取工具")
    print("=" * 50)
    print("\n  1. 下载单个视频")
    print("  2. 批量下载视频")
    print("  3. 启动图形界面")
    print("  4. 查看使用帮助")
    print("  5. 退出")
    print("\n" + "=" * 50)


def download_single():
    """下载单个视频"""
    url = input("\n请输入视频号链接: ").strip()
    if not url:
        print("链接不能为空!")
        return

    output = input("保存目录 (默认: downloads): ").strip() or "downloads"

    from extractor import WechatVideoExtractor

    extractor = WechatVideoExtractor(output_dir=output)

    try:
        print("\n正在解析链接...")
        result = extractor.extract_from_share_link(url)

        print("\n" + "=" * 50)
        print("下载完成!")
        print("=" * 50)
        print(f"视频标题: {result['title']}")
        print(f"视频作者: {result['author']}")
        print(f"文件路径: {result['file_path']}")
        print(f"文件大小: {result['file_size'] / 1024 / 1024:.2f} MB")

    except Exception as e:
        print(f"\n下载失败: {e}")


def batch_download():
    """批量下载视频"""
    file_path = input("\n请输入链接文件路径: ").strip()
    if not file_path or not os.path.exists(file_path):
        print("文件不存在!")
        return

    output = input("保存目录 (默认: downloads): ").strip() or "downloads"
    delay = input("下载间隔秒数 (默认: 2): ").strip() or "2"

    from batch_extractor import extract_urls_from_file, batch_download

    urls = extract_urls_from_file(file_path)
    if not urls:
        print("未找到视频号链接!")
        return

    print(f"\n找到 {len(urls)} 个视频链接")
    confirm = input("是否开始下载? (y/n): ").strip().lower()
    if confirm != "y":
        return

    batch_download(urls, output_dir=output, delay=int(delay))


def show_help():
    """显示帮助信息"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    使用帮助                                  ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  支持的链接格式:                                              ║
║  ───────────────                                             ║
║  • weixin://channels/video/xxxxxx                            ║
║  • https://channels.weixin.qq.com/web/pages/feed/xxxxxx      ║
║                                                              ║
║  命令行用法:                                                  ║
║  ───────────────                                             ║
║  # 下载单个视频                                               ║
║  python extractor.py "链接"                                   ║
║                                                              ║
║  # 批量下载                                                   ║
║  python batch_extractor.py -f urls.txt                       ║
║                                                              ║
║  # 指定保存目录                                               ║
║  python extractor.py -o D:\\Videos "链接"                      ║
║                                                              ║
║  # 启动图形界面                                               ║
║  python gui_extractor.py                                     ║
║                                                              ║
║  获取链接方法:                                                ║
║  ───────────────                                             ║
║  1. 在微信中打开视频号视频                                     ║
║  2. 点击右上角 ... 菜单                                       ║
║  3. 选择"复制链接"                                            ║
║  4. 粘贴到本工具中                                            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")


def main():
    """主函数"""
    # 检查环境
    if not check_python_version():
        input("\n按回车键退出...")
        sys.exit(1)

    if not check_dependencies():
        input("\n按回车键退出...")
        sys.exit(1)

    # 主循环
    while True:
        show_menu()
        choice = input("请选择操作 (1-5): ").strip()

        if choice == "1":
            download_single()
        elif choice == "2":
            batch_download()
        elif choice == "3":
            from gui_extractor import main as gui_main
            gui_main()
        elif choice == "4":
            show_help()
        elif choice == "5":
            print("\n感谢使用，再见!")
            break
        else:
            print("\n无效的选择，请重新输入")

        input("\n按回车键继续...")


if __name__ == "__main__":
    main()
