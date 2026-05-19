"""
🍅 桌面番茄钟 - Pomodoro Timer
A feature-rich desktop Pomodoro timer built with Python tkinter.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import math
import winsound
import json
import os
from datetime import datetime

# ─── Constants ───────────────────────────────────────────────────────────────
COLORS = {
    "bg": "#f0f7f0",
    "fg": "#2d3a2d",
    "accent": "#4caf50",
    "accent2": "#66bb6a",
    "green": "#4caf50",
    "break": "#81c784",
    "blue": "#66bb6a",
    "yellow": "#aed581",
    "gray": "#c8e6c9",
    "light_gray": "#6b8f6b",
    "white": "#ffffff",
    "task_bg": "#e8f5e9",
    "task_fg": "#2d3a2d",
}

TIMES = {
    "focus": 25 * 60,
    "short_break": 5 * 60,
    "long_break": 15 * 60,
}

LABELS = {
    "focus": "专注时间",
    "short_break": "短休息",
    "long_break": "长休息",
}

LONG_BREAK_INTERVAL = 4  # Every 4th break is a long break


class PomodoroApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🍅 番茄钟")
        self.root.geometry("420x620")
        self.root.configure(bg=COLORS["bg"])
        self.root.resizable(False, False)
        self.root.iconbitmap(default="")  # Use default icon

        # Center on screen
        self.root.update_idletasks()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - 420) // 2
        y = (screen_h - 620) // 2
        self.root.geometry(f"420x620+{x}+{y}")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # ─── State ──────────────────────────────────────────────────────
        self.mode = "focus"
        self.time_left = TIMES["focus"]
        self.is_running = False
        self.is_paused = False
        self.pomodoro_count = 0
        self.session_count = 0
        self.cycle_count = 0
        self.timer_id = None
        self.tasks = []
        self.task_vars = []

        # ─── Load saved data ────────────────────────────────────────────
        self.data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".pomodoro_data.json")
        self.load_data()

        # ─── Build UI ───────────────────────────────────────────────────
        self.setup_styles()
        self.build_ui()
        self.update_display()

        # ─── Keyboard shortcuts ─────────────────────────────────────────
        self.root.bind("<space>", lambda e: self.toggle_timer())
        self.root.bind("<r>", lambda e: self.reset_timer())
        self.root.bind("<Escape>", lambda e: self.root.quit())

    # ─── Persistence ────────────────────────────────────────────────────
    def load_data(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, "r") as f:
                    data = json.load(f)
                    self.pomodoro_count = data.get("pomodoro_count", 0)
                    self.session_count = data.get("session_count", 0)
                    self.tasks = data.get("tasks", [])
        except Exception:
            pass

    def save_data(self):
        try:
            data = {
                "pomodoro_count": self.pomodoro_count,
                "session_count": self.session_count,
                "tasks": self.tasks,
                "last_update": datetime.now().isoformat(),
            }
            with open(self.data_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    # ─── UI Setup ───────────────────────────────────────────────────────
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Timer.TButton", font=("Segoe UI", 11, "bold"),
                        padding=(20, 8), background=COLORS["accent"],
                        foreground=COLORS["white"], borderwidth=0)
        style.map("Timer.TButton",
                  background=[("active", COLORS["accent2"])])
        style.configure("Side.TButton", font=("Segoe UI", 10),
                        padding=(12, 6), background=COLORS["gray"],
                        foreground=COLORS["fg"], borderwidth=0)
        style.map("Side.TButton",
                  background=[("active", COLORS["light_gray"])])

    def build_ui(self):
        # ── Header ──────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=COLORS["bg"])
        header.pack(fill="x", pady=(15, 5))
        tk.Label(header, text="🍅 番茄钟", font=("Segoe UI", 18, "bold"),
                 bg=COLORS["bg"], fg=COLORS["white"]).pack()

        # ── Mode tabs ───────────────────────────────────────────────────
        self.tab_frame = tk.Frame(self.root, bg=COLORS["bg"])
        self.tab_frame.pack(pady=(5, 10))

        self.tab_btns = {}
        for mode_key in ["focus", "short_break", "long_break"]:
            text = {"focus": "专注", "short_break": "短休", "long_break": "长休"}[mode_key]
            btn = tk.Button(
                self.tab_frame, text=text,
                font=("Segoe UI", 10),
                bg=COLORS["gray"], fg=COLORS["fg"],
                activebackground=COLORS["light_gray"],
                activeforeground=COLORS["white"],
                relief="flat", padx=16, pady=4,
                borderwidth=0, cursor="hand2",
                command=lambda m=mode_key: self.switch_mode(m),
            )
            btn.pack(side="left", padx=3)
            self.tab_btns[mode_key] = btn
        self.update_tab_styles()

        # ── Timer canvas (circular) ─────────────────────────────────────
        self.canvas_size = 260
        self.canvas = tk.Canvas(
            self.root, width=self.canvas_size, height=self.canvas_size,
            bg=COLORS["bg"], highlightthickness=0,
        )
        self.canvas.pack(pady=(5, 0))

        # Draw static circle background
        cx = cy = self.canvas_size // 2
        r = 105
        self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            outline=COLORS["gray"], width=8,
        )
        # Progress arc (will be updated)
        self.progress_arc = self.canvas.create_arc(
            cx - r, cy - r, cx + r, cy + r,
            start=90, extent=0,
            outline=COLORS["accent"], width=8,
            style="arc",
        )
        # Time text
        self.time_text = self.canvas.create_text(
            cx, cy - 15,
            text="25:00",
            font=("Segoe UI", 44, "bold"),
            fill=COLORS["white"],
        )
        # Mode label
        self.mode_text = self.canvas.create_text(
            cx, cy + 30,
            text=LABELS["focus"],
            font=("Segoe UI", 12),
            fill=COLORS["light_gray"],
        )

        # ── Controls ────────────────────────────────────────────────────
        ctrl_frame = tk.Frame(self.root, bg=COLORS["bg"])
        ctrl_frame.pack(pady=(15, 5))

        self.start_btn = ttk.Button(
            ctrl_frame, text="▶ 开始", style="Timer.TButton",
            command=self.toggle_timer,
        )
        self.start_btn.pack(side="left", padx=5)

        self.reset_btn = ttk.Button(
            ctrl_frame, text="↺ 重置", style="Side.TButton",
            command=self.reset_timer,
        )
        self.reset_btn.pack(side="left", padx=5)

        # ── Stats ───────────────────────────────────────────────────────
        stats_frame = tk.Frame(self.root, bg=COLORS["bg"])
        stats_frame.pack(pady=(5, 5))

        self.stats_label = tk.Label(
            stats_frame,
            text="",
            font=("Segoe UI", 11),
            bg=COLORS["bg"], fg=COLORS["light_gray"],
        )
        self.stats_label.pack()
        self.update_stats()

        # ── Session counter ─────────────────────────────────────────────
        self.session_frame = tk.Frame(self.root, bg=COLORS["bg"])
        self.session_frame.pack(pady=(2, 10))
        self.session_dots = []
        self.update_session_dots()

        # ── Separator ───────────────────────────────────────────────────
        sep_frame = tk.Frame(self.root, bg=COLORS["bg"])
        sep_frame.pack(fill="x", padx=30, pady=(5, 5))
        tk.Frame(sep_frame, height=1, bg=COLORS["light_gray"]).pack(fill="x")

        # ── Task list header ────────────────────────────────────────────
        task_header = tk.Frame(self.root, bg=COLORS["bg"])
        task_header.pack(fill="x", padx=30, pady=(5, 0))

        tk.Label(task_header, text="📋 任务列表",
                 font=("Segoe UI", 11, "bold"),
                 bg=COLORS["bg"], fg=COLORS["fg"]).pack(side="left")

        tk.Label(task_header, text=f"今日: {self.session_count}",
                 font=("Segoe UI", 9),
                 bg=COLORS["bg"], fg=COLORS["light_gray"]).pack(side="right")

        # ── Task input ──────────────────────────────────────────────────
        input_frame = tk.Frame(self.root, bg=COLORS["bg"])
        input_frame.pack(fill="x", padx=30, pady=(5, 0))

        self.task_entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 10),
            bg=COLORS["task_bg"], fg=COLORS["task_fg"],
            insertbackground=COLORS["fg"],
            relief="flat", bd=8,
        )
        self.task_entry.pack(side="left", fill="x", expand=True, ipady=2)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_btn = tk.Button(
            input_frame, text="＋", font=("Segoe UI", 12, "bold"),
            bg=COLORS["accent"], fg=COLORS["white"],
            activebackground=COLORS["accent2"],
            activeforeground=COLORS["white"],
            relief="flat", padx=10, borderwidth=0,
            cursor="hand2", command=self.add_task,
        )
        add_btn.pack(side="right", padx=(5, 0))

        # ── Task list ───────────────────────────────────────────────────
        task_list_frame = tk.Frame(self.root, bg=COLORS["bg"])
        task_list_frame.pack(fill="both", expand=True, padx=30, pady=(5, 15))

        self.task_canvas_inner = tk.Frame(task_list_frame, bg=COLORS["bg"])
        self.task_canvas_inner.pack(fill="both", expand=True)

        self.render_tasks()

    # ─── Tab styles ─────────────────────────────────────────────────────
    def update_tab_styles(self):
        for key, btn in self.tab_btns.items():
            if key == self.mode:
                btn.configure(bg=COLORS["accent"], fg=COLORS["white"])
            else:
                btn.configure(bg=COLORS["gray"], fg=COLORS["fg"])

    # ─── Display update ─────────────────────────────────────────────────
    def update_display(self):
        total = TIMES[self.mode]
        elapsed = total - self.time_left
        progress = elapsed / total if total > 0 else 0

        # Update arc
        extent = -progress * 360
        self.canvas.itemconfig(self.progress_arc, extent=extent)

        # Color based on mode
        color = COLORS["accent"] if self.mode == "focus" else COLORS["break"]
        self.canvas.itemconfig(self.progress_arc, outline=color)

        # Time text
        mins = self.time_left // 60
        secs = self.time_left % 60
        self.canvas.itemconfig(self.time_text, text=f"{mins:02d}:{secs:02d}")

        # Mode label
        self.canvas.itemconfig(self.mode_text, text=LABELS[self.mode])

        # Window title
        if self.is_running and not self.is_paused:
            self.root.title(f"🍅 {mins:02d}:{secs:02d} - {LABELS[self.mode]}")
        else:
            self.root.title("🍅 番茄钟")

    def update_stats(self):
        completed = self.pomodoro_count
        self.stats_label.config(text=f"✅ 已完成 {completed} 个番茄钟")

    def update_session_dots(self):
        for dot in self.session_dots:
            dot.destroy()
        self.session_dots.clear()

        dot_frame = tk.Frame(self.session_frame, bg=COLORS["bg"])
        dot_frame.pack()

        count = self.pomodoro_count % LONG_BREAK_INTERVAL
        for i in range(LONG_BREAK_INTERVAL):
            color = COLORS["accent"] if i < count else COLORS["gray"]
            dot = tk.Label(dot_frame, text="●", font=("Segoe UI", 10),
                           bg=COLORS["bg"], fg=color)
            dot.pack(side="left", padx=2)
            self.session_dots.append(dot)

        label_text = "长休息" if count == 0 else f"第 {count + 1} 个"
        # Show hint after dot row
        hint = tk.Label(dot_frame, text=f"  —  {label_text}",
                        font=("Segoe UI", 8),
                        bg=COLORS["bg"], fg=COLORS["light_gray"])
        hint.pack(side="left", padx=(4, 0))
        self.session_dots.append(hint)

    # ─── Timer logic ────────────────────────────────────────────────────
    def toggle_timer(self):
        if self.is_running and not self.is_paused:
            self.pause_timer()
        else:
            self.start_timer()

    def start_timer(self):
        self.is_running = True
        self.is_paused = False
        self.start_btn.config(text="⏸ 暂停")
        self.tick()

    def pause_timer(self):
        self.is_paused = True
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.start_btn.config(text="▶ 继续")

    def reset_timer(self):
        self.is_running = False
        self.is_paused = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.time_left = TIMES[self.mode]
        self.start_btn.config(text="▶ 开始")
        self.update_display()
        self.update_tab_styles()

    def tick(self):
        if not self.is_running or self.is_paused:
            return

        self.time_left -= 1
        self.update_display()

        if self.time_left <= 0:
            self.timer_complete()
        else:
            self.timer_id = self.root.after(1000, self.tick)

    def timer_complete(self):
        self.is_running = False
        self.start_btn.config(text="▶ 开始")

        # Sound
        try:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
        except Exception:
            pass

        # Flash window
        self.root.attributes("-alpha", 0.7)
        self.root.after(150, lambda: self.root.attributes("-alpha", 1.0))
        self.root.after(300, lambda: self.root.attributes("-alpha", 0.7))
        self.root.after(450, lambda: self.root.attributes("-alpha", 1.0))

        if self.mode == "focus":
            self.pomodoro_count += 1
            self.session_count += 1
            self.update_stats()
            self.save_data()

            # Show completion message
            messagebox.showinfo(
                "🍅 专注完成！",
                f"太棒了！完成了第 {self.pomodoro_count} 个番茄钟！\n建议休息一下再继续~"
            )

            # Auto-switch to break
            self.cycle_count += 1
            if self.cycle_count % LONG_BREAK_INTERVAL == 0:
                self.switch_mode("long_break")
            else:
                self.switch_mode("short_break")
        else:
            messagebox.showinfo(
                "☕ 休息结束",
                "休息时间到，开始新的专注吧！"
            )
            self.switch_mode("focus")

        self.update_session_dots()

    def switch_mode(self, new_mode):
        if self.is_running:
            self.reset_timer()
        self.mode = new_mode
        self.time_left = TIMES[new_mode]
        self.update_display()
        self.update_tab_styles()
        self.update_session_dots()

    # ─── Task management ────────────────────────────────────────────────
    def render_tasks(self):
        for widget in self.task_canvas_inner.winfo_children():
            widget.destroy()
        self.task_vars.clear()

        if not self.tasks:
            empty = tk.Label(
                self.task_canvas_inner,
                text="还没有任务，输入任务后点击 ＋ 添加",
                font=("Segoe UI", 9),
                bg=COLORS["bg"], fg=COLORS["light_gray"],
            )
            empty.pack(pady=(10, 0))
            return

        for i, task in enumerate(self.tasks):
            var = tk.BooleanVar(value=task.get("done", False))
            self.task_vars.append(var)
            frame = tk.Frame(self.task_canvas_inner, bg=COLORS["bg"])

            cb = tk.Checkbutton(
                frame,
                variable=var,
                command=lambda idx=i, v=var: self.toggle_task(idx, v),
                bg=COLORS["bg"], fg=COLORS["task_fg"],
                activebackground=COLORS["bg"],
                selectcolor=COLORS["task_bg"],
                cursor="hand2",
            )
            cb.pack(side="left")

            text = task.get("text", "")
            lbl = tk.Label(
                frame,
                text=text,
                font=("Segoe UI", 10),
                bg=COLORS["bg"],
                fg=COLORS["light_gray"] if task.get("done") else COLORS["task_fg"],
            )
            if task.get("done"):
                lbl.config(fg=COLORS["light_gray"])
            lbl.pack(side="left", padx=(2, 0))

            del_btn = tk.Button(
                frame,
                text="✕",
                font=("Segoe UI", 8),
                bg=COLORS["bg"], fg=COLORS["light_gray"],
                activebackground=COLORS["bg"],
                activeforeground=COLORS["accent"],
                relief="flat", borderwidth=0,
                cursor="hand2",
                command=lambda idx=i: self.delete_task(idx),
            )
            del_btn.pack(side="right")

            frame.pack(fill="x", pady=(1, 0))

    def add_task(self):
        text = self.task_entry.get().strip()
        if not text:
            return
        self.tasks.append({"text": text, "done": False})
        self.task_entry.delete(0, "end")
        self.render_tasks()
        self.save_data()

    def delete_task(self, idx):
        if 0 <= idx < len(self.tasks):
            del self.tasks[idx]
            self.render_tasks()
            self.save_data()

    def toggle_task(self, idx, var):
        if 0 <= idx < len(self.tasks):
            self.tasks[idx]["done"] = var.get()
            self.render_tasks()
            self.save_data()

    # ─── Window events ──────────────────────────────────────────────────
    def on_close(self):
        if self.is_running:
            result = messagebox.askyesno(
                "确认退出",
                "计时器正在运行，确定要退出吗？"
            )
            if not result:
                return
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.save_data()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PomodoroApp()
    app.run()
