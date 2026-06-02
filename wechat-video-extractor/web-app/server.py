#!/usr/bin/env python3
"""
微信视频号视频提取工具 - Web服务端（简单版）
"""

import os
import re
import json
import socket
import time
import hashlib
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

try:
    import requests
    from bs4 import BeautifulSoup
    import qrcode
    from io import BytesIO
    import base64
except ImportError:
    print("请先安装依赖: pip install -r requirements.txt")
    exit(1)

PARSER = 'html.parser'
app = Flask(__name__)
CORS(app)

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


def extract_video_url_from_content(content):
    """从内容中提取视频URL"""
    video_urls = []

    # 各种视频URL模式
    patterns = [
        r'"url"\s*:\s*"(https?://[^"]*\.mp4[^"]*)"',
        r'"videoUrl"\s*:\s*"(https?://[^"]*)"',
        r'"src"\s*:\s*"(https?://[^"]*\.mp4[^"]*)"',
        r'"playUrl"\s*:\s*"(https?://[^"]*)"',
        r'"originUrl"\s*:\s*"(https?://[^"]*)"',
        r'src="(https?://[^"]*\.mp4[^"]*)"',
        r'(https?://[a-zA-Z0-9\-\.]+\.qq\.com/[^\s"\']*\.mp4[^\s"\']*)',
        r'(https?://[a-zA-Z0-9\-\.]+\.qq\.com/[^\s"\']*m3u8[^\s"\']*)',
        r'(https?://finder[^\s"\']+)',
        r'(https?://video[^\s"\']+)',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, content)
        for match in matches:
            url = match if isinstance(match, str) else match[0]
            if url and url.startswith('http') and url not in video_urls:
                # 过滤明显不是视频的
                skip_words = ['icon', 'logo', 'avatar', 'cover', 'thumb', 'image']
                if not any(w in url.lower() for w in skip_words):
                    video_urls.append(url)

    return video_urls


def parse_url(url):
    """解析链接获取视频信息"""
    url = url.strip()

    # 如果是直接的视频URL
    if '.mp4' in url or '.m3u8' in url:
        return {"is_direct": True, "video_url": url}

    # 提取视频ID
    video_id = None

    # 格式: weixin://channels/video/xxxxxx
    match = re.search(r"weixin://channels/video/([a-zA-Z0-9]+)", url)
    if match:
        video_id = match.group(1)

    # 格式: weixin.qq.com/sph/xxxxxx
    if not video_id:
        match = re.search(r"weixin\.qq\.com/sph/([a-zA-Z0-9]+)", url)
        if match:
            video_id = match.group(1)

    # 格式: channels.weixin.qq.com/...feed_id=xxxxxx
    if not video_id:
        match = re.search(r"feed_id=([a-zA-Z0-9]+)", url)
        if match:
            video_id = match.group(1)

    # 格式: 24位ID
    if not video_id:
        match = re.search(r"\b([a-f0-9]{24})\b", url)
        if match:
            video_id = match.group(1)

    if not video_id:
        return {"error": "无法识别链接格式"}

    return {"video_id": video_id}


def try_extract_video(video_id):
    """尝试提取视频"""
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.38(0x18002623) NetType/WIFI Language/zh_CN",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Referer": "https://weixin.qq.com/",
    }

    # 尝试的URL
    urls_to_try = [
        f"https://weixin.qq.com/sph/{video_id}",
        f"https://channels.weixin.qq.com/web/pages/feed?feed_id={video_id}",
        f"https://finder.video.qq.com/v2-bin/videofeed?id={video_id}",
    ]

    for page_url in urls_to_try:
        try:
            response = requests.get(page_url, headers=headers, timeout=15, allow_redirects=True)
            if response.status_code == 200:
                content = response.text
                video_urls = extract_video_url_from_content(content)

                if video_urls:
                    return {
                        "success": True,
                        "video_url": video_urls[0],
                        "all_urls": video_urls,
                        "page_url": page_url,
                    }
        except Exception as e:
            continue

    return {"success": False}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/qrcode")
def get_qrcode():
    ip = get_local_ip()
    port = 5000
    url = f"http://{ip}:{port}"

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    return jsonify({"url": url, "qrcode": f"data:image/png;base64,{img_base64}"})


@app.route("/api/parse", methods=["POST"])
def parse_link():
    data = request.get_json()
    url = data.get("url", "")

    if not url:
        return jsonify({"success": False, "error": "请输入链接"})

    result = parse_url(url)

    if "error" in result:
        return jsonify({"success": False, "error": result["error"]})

    if result.get("is_direct"):
        return jsonify({
            "success": True,
            "video_url": result["video_url"],
            "title": "直接下载",
            "is_direct": True,
        })

    # 尝试提取视频
    video_result = try_extract_video(result["video_id"])

    if video_result.get("success"):
        return jsonify({
            "success": True,
            "video_url": video_result["video_url"],
            "title": "视频号视频",
            "video_id": result["video_id"],
        })
    else:
        # 无法自动提取，返回提示
        return jsonify({
            "success": False,
            "error": "无法自动提取视频，请使用以下方法：\n\n1. 电脑打开视频链接\n2. 按F12打开开发者工具\n3. Network → Media → 找到.mp4链接\n4. 复制链接粘贴到「视频直链下载」框",
            "need_manual": True,
            "video_id": result["video_id"],
        })


@app.route("/api/download", methods=["POST"])
def download():
    data = request.get_json()
    video_url = data.get("video_url", "")
    title = data.get("title", "视频")

    if not video_url:
        return jsonify({"success": False, "error": "视频地址无效"})

    try:
        safe_title = re.sub(r'[\\/:*?"<>|]', "_", title)[:50]
        filename = f"{safe_title}_{int(time.time())}.mp4"
        filepath = DOWNLOAD_DIR / filename

        headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
            "Referer": "https://weixin.qq.com/",
        }

        response = requests.get(video_url, headers=headers, stream=True, timeout=120)
        response.raise_for_status()

        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return jsonify({
            "success": True,
            "filename": filename,
            "filesize": filepath.stat().st_size,
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/api/download_file/<filename>")
def download_file(filename):
    filepath = DOWNLOAD_DIR / filename
    if filepath.exists():
        return send_file(filepath, as_attachment=True)
    return jsonify({"error": "文件不存在"}), 404


@app.route("/api/list")
def list_files():
    files = []
    for f in DOWNLOAD_DIR.glob("*.mp4"):
        files.append({
            "filename": f.name,
            "filesize": f.stat().st_size,
            "created": f.stat().st_ctime,
        })
    files.sort(key=lambda x: x["created"], reverse=True)
    return jsonify(files)


if __name__ == "__main__":
    ip = get_local_ip()
    port = 5000

    print("\n" + "=" * 60)
    print("  微信视频号视频提取工具")
    print("=" * 60)
    print(f"\n  服务已启动!")
    print(f"\n  电脑访问: http://localhost:{port}")
    print(f"  手机访问: http://{ip}:{port}")
    print(f"\n" + "=" * 60)

    app.run(host="0.0.0.0", port=port, debug=True)
