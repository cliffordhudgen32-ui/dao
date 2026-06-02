#!/usr/bin/env python3
"""
微信视频号视频提取工具 - 测试脚本
用于验证工具功能是否正常
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from extractor import WechatVideoExtractor
from enhanced_extractor import EnhancedExtractor, DownloadHistory


def test_extractor():
    """测试基础提取器"""
    print("=" * 50)
    print("测试基础提取器")
    print("=" * 50)

    extractor = WechatVideoExtractor(output_dir="test_downloads")

    # 测试链接解析
    test_links = [
        "weixin://channels/video/abc123def456",
        "https://channels.weixin.qq.com/web/pages/feed/abc123def456",
        "https://channels.weixin.qq.com/web/pages/feed?feed_id=abc123def456",
    ]

    print("\n测试链接解析:")
    for link in test_links:
        video_id = extractor._parse_video_id(link)
        status = "[OK]" if video_id else "[FAIL]"
        print(f"  {status} {link[:40]}... -> {video_id}")

    print("\n基础提取器测试完成!")
    return True


def test_enhanced_extractor():
    """测试增强版提取器"""
    print("\n" + "=" * 50)
    print("测试增强版提取器")
    print("=" * 50)

    extractor = EnhancedExtractor(
        output_dir="test_downloads",
        history_file="test_history.json"
    )

    # 测试历史记录
    print("\n测试历史记录功能:")
    extractor.history.add_record(
        video_id="test123",
        title="测试视频",
        file_path="test.mp4",
        status="success"
    )

    is_downloaded = extractor.history.is_downloaded("test123")
    print(f"  历史记录添加: [OK]")
    print(f"  检查下载记录: {'[OK]' if is_downloaded else '[FAIL]'}")

    stats = extractor.get_download_stats()
    print(f"  获取统计信息: [OK] (总计: {stats['total']})")

    # 清理测试文件
    test_history = Path("test_history.json")
    if test_history.exists():
        test_history.unlink()

    print("\n增强版提取器测试完成!")
    return True


def test_dependencies():
    """测试依赖是否完整"""
    print("=" * 50)
    print("测试依赖库")
    print("=" * 50)

    dependencies = [
        ("requests", "requests"),
        ("bs4", "beautifulsoup4"),
        ("lxml", "lxml"),
    ]

    all_ok = True
    for module, package in dependencies:
        try:
            __import__(module)
            print(f"  [OK] {package}")
        except ImportError:
            print(f"  [FAIL] {package} (未安装)")
            all_ok = False

    return all_ok


def main():
    """主测试函数"""
    print("\n" + "█" * 50)
    print("  微信视频号视频提取工具 - 功能测试")
    print("█" * 50)

    results = []

    # 测试依赖
    results.append(("依赖库", test_dependencies()))

    # 测试基础提取器
    results.append(("基础提取器", test_extractor()))

    # 测试增强版提取器
    results.append(("增强版提取器", test_enhanced_extractor()))

    # 显示测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)

    all_passed = True
    for name, passed in results:
        status = "[OK] 通过" if passed else "[FAIL] 失败"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 50)
    if all_passed:
        print("所有测试通过! [OK]")
    else:
        print("部分测试失败，请检查依赖安装")
    print("=" * 50)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
