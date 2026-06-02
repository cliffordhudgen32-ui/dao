#!/usr/bin/env python3
"""
微信视频号视频提取工具 - 图形界面版本
"""

import os
import re
import sys
import threading
from pathlib import Path
from datetime import datetime

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
except ImportError:
    print("请安装tkinter: sudo apt-get install python3-tk (Linux)")
    print("Windows版本通常自带tkinter")
    sys.exit(1)

from extractor import WechatVideoExtractor


class WechatVideoGUI:
    """微信视频号视频提取工具图形界面"""

    def __init__(self, root):
        self.root = root
        self.root.title("微信视频号视频提取工具")
        self.root.geometry("700x550")
        self.root.minsize(600, 500)

        # 设置图标（可选）
        try:
            self.root.iconbitmap(default="")
        except:
            pass

        # 变量
        self.output_dir = tk.StringVar(value=os.path.join(os.getcwd(), "downloads"))
        self.is_extracting = False

        # 创建界面
        self._create_widgets()

        # 设置样式
        self._setup_styles()

    def _setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.configure("Title.TLabel", font=("微软雅黑", 14, "bold"))
        style.configure("Status.TLabel", font=("微软雅黑", 9))
        style.configure("Extract.TButton", font=("微软雅黑", 10, "bold"))

    def _create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(
            main_frame, text="微信视频号视频提取工具", style="Title.TLabel"
        )
        title_label.pack(pady=(0, 15))

        # 输入区域
        input_frame = ttk.LabelFrame(main_frame, text="视频链接", padding=10)
        input_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 链接输入框
        self.url_text = scrolledtext.ScrolledText(
            input_frame, height=6, wrap=tk.WORD, font=("Consolas", 9)
        )
        self.url_text.pack(fill=tk.BOTH, expand=True)
        self.url_text.insert(
            tk.END,
            "# 在此粘贴视频号链接，每行一个\n"
            "# 支持的格式:\n"
            "# - weixin://channels/video/xxxxxx\n"
            "# - https://channels.weixin.qq.com/web/pages/feed/xxxxxx\n",
        )

        # 提示标签
        hint_label = ttk.Label(
            input_frame,
            text="支持多行输入，每行一个链接",
            style="Status.TLabel",
        )
        hint_label.pack(pady=(5, 0))

        # 设置区域
        settings_frame = ttk.LabelFrame(main_frame, text="设置", padding=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))

        # 输出目录
        dir_frame = ttk.Frame(settings_frame)
        dir_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(dir_frame, text="保存目录:").pack(side=tk.LEFT)
        ttk.Entry(dir_frame, textvariable=self.output_dir).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5)
        )
        ttk.Button(dir_frame, text="浏览...", command=self._browse_directory).pack(
            side=tk.LEFT
        )

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))

        self.extract_button = ttk.Button(
            button_frame,
            text="开始提取",
            style="Extract.TButton",
            command=self._start_extraction,
        )
        self.extract_button.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame, text="清空输入", command=self._clear_input
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame, text="打开输出目录", command=self._open_output_dir
        ).pack(side=tk.RIGHT)

        # 状态栏
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X)

        self.status_label = ttk.Label(
            status_frame, text="就绪", style="Status.TLabel"
        )
        self.status_label.pack(side=tk.LEFT)

        self.progress = ttk.Progressbar(status_frame, mode="indeterminate")
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

    def _browse_directory(self):
        """浏览选择输出目录"""
        directory = filedialog.askdirectory(
            title="选择视频保存目录",
            initialdir=self.output_dir.get(),
        )
        if directory:
            self.output_dir.set(directory)

    def _clear_input(self):
        """清空输入框"""
        self.url_text.delete("1.0", tk.END)

    def _open_output_dir(self):
        """打开输出目录"""
        output_dir = self.output_dir.get()
        if os.path.exists(output_dir):
            os.startfile(output_dir) if sys.platform == "win32" else os.system(
                f'open "{output_dir}"'
            )
        else:
            messagebox.showwarning("警告", "目录不存在")

    def _extract_urls_from_text(self, text):
        """从文本中提取URL"""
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

    def _start_extraction(self):
        """开始提取视频"""
        if self.is_extracting:
            return

        # 获取输入文本
        input_text = self.url_text.get("1.0", tk.END)

        # 提取URL
        urls = self._extract_urls_from_text(input_text)

        if not urls:
            messagebox.showwarning("警告", "未找到有效的视频号链接")
            return

        # 确认操作
        if not messagebox.askyesno(
            "确认", f"找到 {len(urls)} 个视频链接，是否开始下载？"
        ):
            return

        # 在新线程中执行下载
        self.is_extracting = True
        self.extract_button.config(state="disabled")
        self.progress.start()
        self.status_label.config(text=f"正在下载... 0/{len(urls)}")

        thread = threading.Thread(target=self._extract_videos, args=(urls,), daemon=True)
        thread.start()

    def _extract_videos(self, urls):
        """在后台线程中提取视频"""
        extractor = WechatVideoExtractor(output_dir=self.output_dir.get())
        success_count = 0
        fail_count = 0

        for i, url in enumerate(urls, 1):
            # 更新状态
            self.root.after(
                0,
                lambda i=i, url=url: self.status_label.config(
                    text=f"[{i}/{len(urls)}] 正在处理: {url[:50]}..."
                ),
            )

            try:
                result = extractor.extract_from_share_link(url)
                success_count += 1
                self._log_message(f"✓ 下载成功: {result['title']}")
            except Exception as e:
                fail_count += 1
                self._log_message(f"✗ 下载失败: {e}")

        # 完成
        self.root.after(0, self._extraction_complete, success_count, fail_count, len(urls))

    def _extraction_complete(self, success, fail, total):
        """提取完成回调"""
        self.is_extracting = False
        self.extract_button.config(state="normal")
        self.progress.stop()
        self.status_label.config(text=f"完成! 成功: {success}, 失败: {fail}, 总计: {total}")

        # 显示完成对话框
        messagebox.showinfo(
            "完成",
            f"批量下载完成!\n\n"
            f"成功: {success}\n"
            f"失败: {fail}\n"
            f"总计: {total}\n\n"
            f"保存位置: {self.output_dir.get()}",
        )

    def _log_message(self, message):
        """记录日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._log(f"[{timestamp}] {message}")

    def _log(self, message):
        """添加日志到输入框"""
        def update():
            self.url_text.insert(tk.END, f"\n{message}")
            self.url_text.see(tk.END)
        self.root.after(0, update)


def main():
    """主函数"""
    root = tk.Tk()
    app = WechatVideoGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
