#!/usr/bin/env python3
"""
微信视频号视频提取工具 - 演示脚本
展示工具的核心功能
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from extractor import WechatVideoExtractor


def demo_link_parsing():
    """演示链接解析功能"""
    print("\n" + "=" * 60)
    print("  演示1: 链接解析功能")
    print("=" * 60)

    extractor = WechatVideoExtractor()

    test_links = [
        ("微信协议链接", "weixin://channels/video/abc123def456ghi789"),
        ("HTTPS链接", "https://channels.weixin.qq.com/web/pages/feed/abc123def456ghi789"),
        ("带参数链接", "https://channels.weixin.qq.com/web/pages/feed?feed_id=abc123def456ghi789"),
        ("混合内容", "复制这个链接: weixin://channels/video/xyz789abc123def456"),
    ]

    for name, link in test_links:
        video_id = extractor._parse_video_id(link)
        print(f"\n  [{name}]")
        print(f"  输入: {link}")
        print(f"  输出: {video_id}")
        print(f"  状态: {'成功' if video_id else '失败'}")


def demo_url_extraction():
    """演示URL提取功能"""
    print("\n" + "=" * 60)
    print("  演示2: HTML内容URL提取")
    print("=" * 60)

    extractor = WechatVideoExtractor()

    sample_html = """
    <html>
    <body>
        <p>看看这个视频: weixin://channels/video/abc123def456</p>
        <a href="https://channels.weixin.qq.com/web/pages/feed/xyz789abc123">视频链接</a>
        <div data-feed-id="mno456pqr789">视频内容</div>
    </body>
    </html>
    """

    urls = extractor.extract_from_html(sample_html)
    print(f"\n  输入HTML内容长度: {len(sample_html)} 字符")
    print(f"  提取到的链接数量: {len(urls)}")
    for i, url in enumerate(urls, 1):
        print(f"  {i}. {url}")


def demo_output_directory():
    """演示输出目录创建"""
    print("\n" + "=" * 60)
    print("  演示3: 输出目录管理")
    print("=" * 60)

    test_dirs = ["downloads", "videos"]

    for dir_name in test_dirs:
        extractor = WechatVideoExtractor(output_dir=dir_name)
        exists = extractor.output_dir.exists()
        print(f"\n  目录: {dir_name}")
        print(f"  状态: {'已存在' if exists else '已创建'}")
        print(f"  路径: {extractor.output_dir.absolute()}")

        # 清理测试目录
        if not exists and extractor.output_dir.exists():
            try:
                extractor.output_dir.rmdir()
            except:
                pass


def main():
    """主演示函数"""
    print("\n" + "█" * 60)
    print("█" + " " * 58 + "█")
    print("█    微信视频号视频提取工具 - 功能演示" + " " * 21 + "█")
    print("█" + " " * 58 + "█")
    print("█" * 60)

    try:
        # 运行演示
        demo_link_parsing()
        demo_url_extraction()
        demo_output_directory()

        # 总结
        print("\n" + "=" * 60)
        print("  演示完成!")
        print("=" * 60)
        print("\n  核心功能:")
        print("  [OK] 支持多种链接格式解析")
        print("  [OK] 从HTML内容提取链接")
        print("  [OK] 自动创建输出目录")
        print("\n  使用方法:")
        print("  1. 快速开始: python quick_start.py")
        print("  2. 命令行: python extractor.py '链接'")
        print("  3. 图形界面: python gui_extractor.py")
        print("\n" + "=" * 60)

    except Exception as e:
        print(f"\n演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
