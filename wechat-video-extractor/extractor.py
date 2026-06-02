#!/usr/bin/env python3
"""
微信视频号视频提取工具
用于从微信视频号分享链接下载视频到本地
"""

import re
import os
import sys
import json
import hashlib
import time
from urllib.parse import urlparse, parse_qs
from pathlib import Path

try:
    import requests
except ImportError:
    print("请先安装依赖: pip install requests")
    sys.exit(1)

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("请先安装依赖: pip install beautifulsoup4 lxml")
    sys.exit(1)


class WechatVideoExtractor:
    """微信视频号视频提取器"""

    # 模拟微信客户端的User-Agent
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 MicroMessenger/7.0.20"
    )

    # 视频号API端点
    VIDEO_API = "https://channels.weixin.qq.com/web/pages/feed"

    def __init__(self, output_dir="downloads"):
        """
        初始化提取器

        Args:
            output_dir: 视频保存目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": self.USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": "https://weixin.qq.com/",
        })

    def extract_from_share_link(self, share_link):
        """
        从分享链接提取视频

        Args:
            share_link: 微信视频号分享链接

        Returns:
            dict: 包含视频信息和文件路径的字典
        """
        print(f"正在解析分享链接...")

        # 解析链接获取视频ID
        video_id = self._parse_video_id(share_link)
        if not video_id:
            raise ValueError("无法从链接中解析出视频ID，请检查链接格式")

        print(f"视频ID: {video_id}")

        # 获取视频页面内容
        video_info = self._get_video_info(video_id)
        if not video_info:
            raise ValueError("无法获取视频信息，可能链接已失效或需要登录")

        # 下载视频
        file_path = self._download_video(video_info)

        return {
            "video_id": video_id,
            "title": video_info.get("title", "未知标题"),
            "author": video_info.get("author", "未知作者"),
            "file_path": str(file_path),
            "file_size": file_path.stat().st_size if file_path.exists() else 0,
        }

    def _parse_video_id(self, share_link):
        """
        从分享链接中解析视频ID

        支持的链接格式:
        - weixin://channels/video/xxxxxx
        - https://channels.weixin.qq.com/web/pages/feed/xxxxxx
        - https://channels.weixin.qq.com/web/pages/feed?feed_id=xxxxxx
        - 包含视频ID的文本内容
        """
        share_link = share_link.strip()

        # 格式1: weixin://channels/video/xxxxxx
        match = re.search(r"weixin://channels/video/([a-zA-Z0-9]+)", share_link)
        if match:
            return match.group(1)

        # 格式2: https://channels.weixin.qq.com/web/pages/feed/xxxxxx
        match = re.search(
            r"channels\.weixin\.qq\.com/web/pages/feed/([a-zA-Z0-9]+)", share_link
        )
        if match:
            return match.group(1)

        # 格式3: URL参数形式 feed_id=xxxxxx
        match = re.search(r"feed_id=([a-zA-Z0-9]+)", share_link)
        if match:
            return match.group(1)

        # 格式4: 从文本中提取可能的视频ID (24位十六进制字符串)
        match = re.search(r"\b([a-f0-9]{24})\b", share_link)
        if match:
            return match.group(1)

        return None

    def _get_video_info(self, video_id):
        """
        获取视频详细信息

        Args:
            video_id: 视频ID

        Returns:
            dict: 视频信息
        """
        try:
            # 尝试访问视频页面
            url = f"{self.VIDEO_API}?feed_id={video_id}"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            # 解析页面内容
            soup = BeautifulSoup(response.text, "lxml")

            # 提取视频信息
            video_info = {
                "video_id": video_id,
                "title": self._extract_title(soup),
                "author": self._extract_author(soup),
                "video_url": self._extract_video_url(soup, response.text),
                "cover_url": self._extract_cover_url(soup),
            }

            return video_info

        except requests.RequestException as e:
            print(f"请求失败: {e}")
            return None

    def _extract_title(self, soup):
        """提取视频标题"""
        # 尝试从meta标签提取
        title_meta = soup.find("meta", property="og:title")
        if title_meta:
            return title_meta.get("content", "未知标题")

        # 尝试从页面元素提取
        title_elem = soup.find(class_=re.compile(r"title|name", re.I))
        if title_elem:
            return title_elem.get_text(strip=True)

        return "未知标题"

    def _extract_author(self, soup):
        """提取作者信息"""
        # 尝试从meta标签提取
        author_meta = soup.find("meta", property="og:article:author")
        if author_meta:
            return author_meta.get("content", "未知作者")

        # 尝试从页面元素提取
        author_elem = soup.find(class_=re.compile(r"author|nickname|name", re.I))
        if author_elem:
            return author_elem.get_text(strip=True)

        return "未知作者"

    def _extract_video_url(self, soup, html_content):
        """
        提取视频真实地址

        视频号视频通常通过JavaScript动态加载，需要从页面脚本中提取
        """
        # 方法1: 从script标签中提取视频URL
        scripts = soup.find_all("script")
        for script in scripts:
            if script.string:
                # 查找视频URL模式
                patterns = [
                    r'"videoUrl"\s*:\s*"(https?://[^"]+\.mp4[^"]*)"',
                    r'"url"\s*:\s*"(https?://[^"]+\.mp4[^"]*)"',
                    r'"src"\s*:\s*"(https?://[^"]+\.mp4[^"]*)"',
                    r'videoSrc\s*[=:]\s*"(https?://[^"]+\.mp4[^"]*)"',
                    r'"playUrl"\s*:\s*"(https?://[^"]+)"',
                    r'"url"\s*:\s*"(https?://[^"]+m3u8[^"]*)"',
                ]
                for pattern in patterns:
                    match = re.search(pattern, script.string)
                    if match:
                        return match.group(1)

        # 方法2: 从data属性中提取
        video_elem = soup.find("video")
        if video_elem:
            src = video_elem.get("src") or video_elem.get("data-src")
            if src:
                return src

        # 方法3: 从页面JSON数据中提取
        json_match = re.search(r"window\.__INITIAL_STATE__\s*=\s*({.+?});", html_content)
        if json_match:
            try:
                data = json.loads(json_match.group(1))
                return self._find_video_url_in_json(data)
            except json.JSONDecodeError:
                pass

        return None

    def _find_video_url_in_json(self, data, depth=0):
        """递归在JSON数据中查找视频URL"""
        if depth > 10:  # 防止无限递归
            return None

        if isinstance(data, dict):
            for key, value in data.items():
                if key in ("videoUrl", "url", "src", "playUrl", "videoSrc"):
                    if isinstance(value, str) and (
                        "mp4" in value or "m3u8" in value or "video" in value
                    ):
                        return value
                result = self._find_video_url_in_json(value, depth + 1)
                if result:
                    return result
        elif isinstance(data, list):
            for item in data:
                result = self._find_video_url_in_json(item, depth + 1)
                if result:
                    return result

        return None

    def _extract_cover_url(self, soup):
        """提取封面图URL"""
        cover_meta = soup.find("meta", property="og:image")
        if cover_meta:
            return cover_meta.get("content")
        return None

    def _download_video(self, video_info):
        """
        下载视频文件

        Args:
            video_info: 视频信息字典

        Returns:
            Path: 下载的文件路径
        """
        video_url = video_info.get("video_url")
        if not video_url:
            raise ValueError("无法获取视频下载地址")

        # 生成文件名
        title = video_info.get("title", "unknown")
        # 清理文件名中的非法字符
        safe_title = re.sub(r'[\\/:*?"<>|]', "_", title)[:50]
        timestamp = int(time.time())
        filename = f"{safe_title}_{timestamp}.mp4"
        file_path = self.output_dir / filename

        print(f"正在下载视频: {title}")
        print(f"下载地址: {video_url[:100]}...")

        try:
            response = self.session.get(video_url, stream=True, timeout=60)
            response.raise_for_status()

            # 获取文件大小
            total_size = int(response.headers.get("content-length", 0))
            downloaded = 0

            with open(file_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"\r下载进度: {progress:.1f}%", end="", flush=True)

            print()  # 换行
            print(f"下载完成: {file_path}")

            return file_path

        except requests.RequestException as e:
            raise RuntimeError(f"下载失败: {e}")

    def extract_from_html(self, html_content):
        """
        从HTML内容中提取视频链接

        Args:
            html_content: 包含视频号内容的HTML文本

        Returns:
            list: 找到的视频链接列表
        """
        links = []

        # 查找视频号链接
        patterns = [
            r"weixin://channels/video/[a-zA-Z0-9]+",
            r"https?://channels\.weixin\.qq\.com/web/pages/feed/[a-zA-Z0-9]+",
            r"feed_id=[a-zA-Z0-9]{24}",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, html_content)
            links.extend(matches)

        return list(set(links))  # 去重


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description="微信视频号视频提取工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python extractor.py https://channels.weixin.qq.com/web/pages/feed/xxxxxx
  python extractor.py "weixin://channels/video/xxxxxx"
  python extractor.py -o my_videos https://...
        """,
    )

    parser.add_argument("url", help="视频号分享链接或包含链接的文本")
    parser.add_argument(
        "-o", "--output", default="downloads", help="视频保存目录 (默认: downloads)"
    )
    parser.add_argument("--html", action="store_true", help="将输入视为HTML内容")

    args = parser.parse_args()

    # 创建提取器
    extractor = WechatVideoExtractor(output_dir=args.output)

    try:
        if args.html:
            # 从HTML内容提取链接
            links = extractor.extract_from_html(args.url)
            if not links:
                print("未找到视频号链接")
                return

            print(f"找到 {len(links)} 个视频链接:")
            for link in links:
                print(f"  - {link}")

            # 逐个下载
            for link in links:
                try:
                    result = extractor.extract_from_share_link(link)
                    print(f"\n成功下载: {result['title']}")
                    print(f"保存位置: {result['file_path']}")
                except Exception as e:
                    print(f"\n下载失败 [{link}]: {e}")
        else:
            # 直接提取单个链接
            result = extractor.extract_from_share_link(args.url)

            print("\n" + "=" * 50)
            print("提取完成!")
            print("=" * 50)
            print(f"视频标题: {result['title']}")
            print(f"视频作者: {result['author']}")
            print(f"文件路径: {result['file_path']}")
            print(f"文件大小: {result['file_size'] / 1024 / 1024:.2f} MB")

    except Exception as e:
        print(f"\n错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
