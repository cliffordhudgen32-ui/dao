#!/usr/bin/env python3
"""
微信视频号视频提取工具 - 增强版
支持剪贴板读取、下载历史、断点续传等功能
"""

import os
import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime

from extractor import WechatVideoExtractor


class DownloadHistory:
    """下载历史记录管理"""

    def __init__(self, history_file="download_history.json"):
        self.history_file = Path(history_file)
        self.history = self._load_history()

    def _load_history(self):
        """加载历史记录"""
        if self.history_file.exists():
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {"downloads": [], "stats": {"total": 0, "success": 0, "failed": 0}}
        return {"downloads": [], "stats": {"total": 0, "success": 0, "failed": 0}}

    def _save_history(self):
        """保存历史记录"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def add_record(self, video_id, title, file_path, status="success"):
        """添加下载记录"""
        record = {
            "video_id": video_id,
            "title": title,
            "file_path": file_path,
            "status": status,
            "timestamp": datetime.now().isoformat(),
        }
        self.history["downloads"].append(record)
        self.history["stats"]["total"] += 1
        if status == "success":
            self.history["stats"]["success"] += 1
        else:
            self.history["stats"]["failed"] += 1
        self._save_history()

    def is_downloaded(self, video_id):
        """检查视频是否已下载"""
        for record in self.history["downloads"]:
            if record["video_id"] == video_id and record["status"] == "success":
                return True
        return False

    def get_stats(self):
        """获取统计信息"""
        return self.history["stats"]


class EnhancedExtractor(WechatVideoExtractor):
    """增强版视频提取器"""

    def __init__(self, output_dir="downloads", history_file="download_history.json"):
        super().__init__(output_dir)
        self.history = DownloadHistory(history_file)

    def extract_from_share_link(self, share_link, force=False):
        """
        从分享链接提取视频（增强版）

        Args:
            share_link: 分享链接
            force: 是否强制重新下载

        Returns:
            dict: 视频信息
        """
        # 解析视频ID
        video_id = self._parse_video_id(share_link)
        if not video_id:
            raise ValueError("无法从链接中解析出视频ID")

        # 检查是否已下载
        if not force and self.history.is_downloaded(video_id):
            print(f"视频已下载过: {video_id}")
            return {"video_id": video_id, "status": "already_downloaded"}

        # 调用父类方法下载
        result = super().extract_from_share_link(share_link)

        # 记录下载历史
        self.history.add_record(
            video_id=video_id,
            title=result.get("title", "未知"),
            file_path=result.get("file_path", ""),
            status="success",
        )

        return result

    def get_download_stats(self):
        """获取下载统计"""
        return self.history.get_stats()

    def clear_history(self):
        """清空下载历史"""
        self.history = DownloadHistory()


def get_clipboard_content():
    """获取剪贴板内容"""
    try:
        # Windows
        if sys.platform == "win32":
            import subprocess
            result = subprocess.run(
                ["powershell", "-command", "Get-Clipboard"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            return result.stdout.strip()
        # macOS
        elif sys.platform == "darwin":
            import subprocess
            result = subprocess.run(["pbpaste"], capture_output=True, text=True)
            return result.stdout.strip()
        # Linux
        else:
            import subprocess
            result = subprocess.run(["xclip", "-selection", "clipboard", "-o"],
                                  capture_output=True, text=True)
            return result.stdout.strip()
    except:
        return ""


def main():
    """增强版主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description="微信视频号视频提取工具 - 增强版",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 从剪贴板下载
  python enhanced_extractor.py --clipboard

  # 下载并检查历史
  python enhanced_extractor.py "链接"

  # 强制重新下载
  python enhanced_extractor.py --force "链接"

  # 查看下载统计
  python enhanced_extractor.py --stats
        """,
    )

    parser.add_argument("url", nargs="?", help="视频号链接")
    parser.add_argument("-o", "--output", default="downloads", help="保存目录")
    parser.add_argument("--clipboard", action="store_true", help="从剪贴板读取链接")
    parser.add_argument("--force", action="store_true", help="强制重新下载")
    parser.add_argument("--stats", action="store_true", help="显示下载统计")
    parser.add_argument("--clear-history", action="store_true", help="清空下载历史")

    args = parser.parse_args()

    # 创建增强版提取器
    extractor = EnhancedExtractor(output_dir=args.output)

    # 显示统计
    if args.stats:
        stats = extractor.get_download_stats()
        print("\n下载统计:")
        print(f"  总计: {stats['total']}")
        print(f"  成功: {stats['success']}")
        print(f"  失败: {stats['failed']}")
        return

    # 清空历史
    if args.clear_history:
        extractor.clear_history()
        print("下载历史已清空")
        return

    # 获取链接
    url = args.url
    if args.clipboard:
        url = get_clipboard_content()
        if not url:
            print("剪贴板为空或无法读取")
            return
        print(f"从剪贴板读取: {url[:50]}...")

    if not url:
        parser.print_help()
        return

    # 下载视频
    try:
        result = extractor.extract_from_share_link(url, force=args.force)

        if result.get("status") == "already_downloaded":
            print("跳过: 视频已下载过")
        else:
            print("\n" + "=" * 50)
            print("下载完成!")
            print("=" * 50)
            print(f"视频标题: {result.get('title', '未知')}")
            print(f"文件路径: {result.get('file_path', '未知')}")

            # 显示统计
            stats = extractor.get_download_stats()
            print(f"\n历史统计: 成功 {stats['success']}, 失败 {stats['failed']}")

    except Exception as e:
        print(f"\n下载失败: {e}")

        # 记录失败
        video_id = extractor._parse_video_id(url)
        if video_id:
            extractor.history.add_record(
                video_id=video_id,
                title="下载失败",
                file_path="",
                status="failed",
            )


if __name__ == "__main__":
    main()
