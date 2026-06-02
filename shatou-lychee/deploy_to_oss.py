#!/usr/bin/env python3
"""
沙头荔枝网页 - 阿里云 OSS 一键部署脚本

使用前准备：
1. pip install oss2
2. 在阿里云控制台获取 AccessKey ID 和 Secret
   → https://ram.console.aliyun.com/manage/ak
3. 修改下面三个配置项
"""

import os
import sys

# ========== 配置区 ==========
# 替换为你的阿里云 OSS 配置
OSS_ACCESS_KEY_ID = "your-access-key-id"          # ← 改成你的 AccessKey ID
OSS_ACCESS_KEY_SECRET = "your-access-key-secret"  # ← 改成你的 AccessKey Secret
OSS_BUCKET_NAME = "shatou-lychee"                  # ← 改成你的 Bucket 名称
OSS_ENDPOINT = "oss-cn-shenzhen.aliyuncs.com"     # ← 改成你的 Bucket 所在区域端点
# ============================


def deploy():
    try:
        import oss2
    except ImportError:
        print("❌ 未安装 oss2，正在自动安装...")
        os.system(f"{sys.executable} -m pip install oss2 -q")
        import oss2

    # 1. 验证配置
    if "your-" in OSS_ACCESS_KEY_ID or "your-" in OSS_ACCESS_KEY_SECRET:
        print("=" * 60)
        print("⚠️  请先修改脚本中的 AccessKey 配置！")
        print()
        print("获取方式：")
        print("  1. 登录阿里云控制台")
        print("  2. 访问 https://ram.console.aliyun.com/manage/ak")
        print("  3. 创建或查看 AccessKey")
        print("  4. 将 AccessKey ID 和 Secret 填入本脚本顶部")
        print("=" * 60)
        sys.exit(1)

    # 2. 连接 OSS
    print("🔗 正在连接阿里云 OSS...")
    auth = oss2.Auth(OSS_ACCESS_KEY_ID, OSS_ACCESS_KEY_SECRET)
    bucket = oss2.Bucket(auth, OSS_ENDPOINT, OSS_BUCKET_NAME)

    # 3. 检查 Bucket 是否存在
    try:
        bucket.get_bucket_info()
        print(f"✅ Bucket [{OSS_BUCKET_NAME}] 已就绪")
    except oss2.exceptions.NoSuchBucket:
        print(f"❌ Bucket [{OSS_BUCKET_NAME}] 不存在！")
        print("   请先在阿里云控制台创建 Bucket：")
        print("   https://oss.console.aliyun.com")
        sys.exit(1)

    # 4. 上传文件
    script_dir = os.path.dirname(os.path.abspath(__file__))
    files_to_upload = []

    # 收集 shatou-lychee 目录下所有文件
    for root, dirs, files in os.walk(script_dir):
        # 跳过隐藏目录和 __pycache__
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, script_dir).replace('\\', '/')
            files_to_upload.append((full_path, rel_path))

    if not files_to_upload:
        print("❌ 未找到可上传的文件！")
        sys.exit(1)

    print(f"\n📦 找到 {len(files_to_upload)} 个文件，开始上传：")
    print("-" * 60)

    success_count = 0
    fail_count = 0

    for full_path, rel_path in files_to_upload:
        try:
            # 设置 Content-Type
            content_type = None
            if rel_path.endswith('.html'):
                content_type = 'text/html; charset=utf-8'
            elif rel_path.endswith('.css'):
                content_type = 'text/css'
            elif rel_path.endswith('.js'):
                content_type = 'application/javascript'
            elif rel_path.endswith('.jpg') or rel_path.endswith('.jpeg'):
                content_type = 'image/jpeg'
            elif rel_path.endswith('.png'):
                content_type = 'image/png'
            elif rel_path.endswith('.gif'):
                content_type = 'image/gif'
            elif rel_path.endswith('.ico'):
                content_type = 'image/x-icon'

            headers = {}
            if content_type:
                headers['Content-Type'] = content_type

            file_size = os.path.getsize(full_path)
            size_str = f"{file_size / 1024:.1f}KB" if file_size < 1024*1024 else f"{file_size / 1024 / 1024:.1f}MB"

            print(f"  📄 {rel_path} ({size_str}) ... ", end="", flush=True)

            # 上传文件
            bucket.put_object_from_file(
                rel_path,  # OSS 上的路径
                full_path,  # 本地文件路径
                headers=headers
            )

            print("✅")
            success_count += 1

        except Exception as e:
            print(f"❌ 失败: {e}")
            fail_count += 1

    # 5. 设置 index.html 为默认首页（需要开启静态网站托管）
    print("\n" + "=" * 60)
    print(f"📊 上传完成：成功 {success_count} 个，失败 {fail_count} 个")
    print("=" * 60)

    # 6. 输出访问地址
    oss_url = f"http://{OSS_BUCKET_NAME}.{OSS_ENDPOINT}"
    website_url = f"http://{OSS_BUCKET_NAME}.{OSS_ENDPOINT}/index.html"

    print(f"\n🌐 访问地址：")
    print(f"   OSS 直链:  {website_url}")
    print(f"\n💡 如果你已开启「静态网站托管」，还可以用自定义域名访问：")
    print(f"   控制台 → Bucket → 基础设置 → 静态页面 → 开启")
    print(f"   开启后访问地址会变成：")
    print(f"   http://{OSS_BUCKET_NAME}.{OSS_ENDPOINT.replace('oss-', '')}")
    print()

    # 7. 提示开启静态网站托管
    print("📋 下一步操作（如果还没做）：")
    print("   1. 登录 OSS 控制台: https://oss.console.aliyun.com")
    print(f"   2. 进入 Bucket [{OSS_BUCKET_NAME}]")
    print("   3. 基础设置 → 静态页面 → 开启静态托管")
    print("   4. 默认首页填: index.html")
    print("   5. 保存后即可通过外网访问")
    print()
    print("🔒 如果需要绑定自己的域名（如 www.shatoulychee.com）：")
    print("   1. 购买域名并完成备案（阿里云可直接备案）")
    print("   2. 在 OSS 控制台绑定自定义域名")
    print("   3. 配置 CNAME 解析到 OSS 地址")


if __name__ == "__main__":
    deploy()
