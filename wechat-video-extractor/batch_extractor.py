#!/usr/bin/env python3
"""
微信视频号视频批量提取工具
支持从文件或剪贴板批量下载视频
"""

import os
import sys
import re
from pathlib import Path
from extractor import WechatVideoExtractor


def extract_urls_from_file(file_path):
    """
    从文件中提取视频号链接

    Args:
        file_path: 文件路径

    Returns:
        list: 视频链接列表
    """
    urls = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 查找所有可能的视频号链接
        patterns = [
            r"weixin://channels/video/[a-zA-Z0-9]+",
            r"https?://channels\.weixin\.qq\.com/web/pages/feed/[a-zA-Z0-9]+",
            r"feed_id=[a-zA-Z0-9]{24}",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            urls.extend(matches)

        # 去重
        urls = list(set(urls))

    except Exception as e:
        print(f"读取文件失败: {e}")

    return urls


def extract_urls_from_text(text):
    """
    从文本中提取视频号链接

    Args:
        text: 文本内容

    Returns:
        list: 视频链接列表
    """
    urls = []
    patterns = [
        r"weixin://channels/video/[a-zA-Z0-9]+",
        r"https?://channels\.weixin\.qq\.com/web/pages/feed/[a-zA-Z0-9]+",
        r"feed_id=[a-zA-Z0-9]{24}",
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text)
        urls.extend(matches)

    return list(set(urls))


def batch_download(urls, output_dir="downloads", delay=2):
    """
    批量下载视频

    Args:
        urls: 视频链接列表
        output_dir: 保存目录
        delay: 下载间隔(秒)
    """
    import time

    extractor = WechatVideoExtractor(output_dir=output_dir)
    success_count = 0
    fail_count = 0

    print(f"\n开始批量下载，共 {len(urls)} 个视频")
    print("=" * 50)

    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] 正在处理: {url}")

        try:
            result = extractor.extract_from_share_link(url)
            print(f"✓ 下载成功: {result['title']}")
            print(f"  保存位置: {result['file_path']}")
            success_count += 1
        except Exception as e:
            print(f"✗ 下载失败: {e}")
            fail_count += 1

        # 下载间隔，避免请求过快
        if i < len(urls):
            time.sleep(delay)

    print("\n" + "=" * 50)
    print(f"批量下载完成!")
    print(f"成功: {success_count}")
    print(f"失败: {fail_count}")
    print(f"总计: {len(urls)}")


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description="微信视频号视频批量提取工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 从文件批量下载
  python batch_extractor.py -f urls.txt

  # 从文本内容提取并下载
  python batch_extractor.py -t "包含链接的文本"

  # 从标准输入读取 (用于管道)
  cat urls.txt | python batch_extractor.py

  # 指定输出目录和延迟
  python batch_extractor.py -f urls.txt -o videos --delay 3
        """,
    )

    parser.add_argument("-f", "--file", help="包含视频链接的文件路径")
    parser.add_argument("-t", "--text", help="包含视频链接的文本内容")
    parser.add_argument(
        "-o", "--output", default="downloads", help="视频保存目录 (默认: downloads)"
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=2,
        help="下载间隔秒数，避免请求过快 (默认: 2)",
    )

    args = parser.parse_args()

    urls = []

    # 从文件提取链接
    if args.file:
        if not os.path.exists(args.file):
            print(f"文件不存在: {args.file}")
            sys.exit(1)
        urls = extract_urls_from_file(args.file)

    # 从文本提取链接
    elif args.text:
        urls = extract_urls_from_text(args.text)

    # 从标准输入读取
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
        urls = extract_urls_from_text(content)

    else:
        print("请指定输入来源: -f 文件, -t 文本, 或通过管道输入")
        parser.print_help()
        sys.exit(1)

    if not urls:
        print("未找到视频号链接")
        sys.exit(1)

    print(f"找到 {len(urls)} 个视频链接")

    # 批量下载
    batch_download(urls, output_dir=args.output, delay=args.delay)


if __name__ == "__main__":
    main()
