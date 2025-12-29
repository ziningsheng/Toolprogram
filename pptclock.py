import tkinter as tk
from tkinter import font
import threading
import time
from pynput import keyboard
import pyautogui


class PPTCountdown:
    def __init__(self, root):
        self.root = root
        self.countdown_seconds = 600  # 10分钟=600秒
        self.is_running = False

        # 窗口配置 - 置顶、无框、透明背景
        self.root.attributes('-topmost', True)  # 置顶
        self.root.overrideredirect(True)  # 隐藏标题栏和边框
        self.root.geometry('200x80+100+100')  # 初始大小和位置 (宽x高+X+Y)
        self.root.configure(bg='#000000')  # 背景色（用于透明）
        self.root.attributes('-transparentcolor', '#000000')  # 设置透明色

        # 调整大小相关变量
        self.resizing = False  # 是否正在调整大小
        self.resize_start_x = 0
        self.resize_start_y = 0
        self.min_width = 100  # 最小宽度
        self.min_height = 40  # 最小高度

        # 创建字体（初始透明度更低，倒计时开始后变清晰）
        self.count_font = font.Font(family='微软雅黑', size=36, weight='bold')

        # 倒计时显示标签
        self.count_label = tk.Label(
            root,
            text='按1开始',
            font=self.count_font,
            fg='#888888',  # 极低透明度（更淡），可自行调整（#111111更淡，#444444稍浓）
            bg='#000000'
        )
        self.count_label.pack(expand=True, fill='both')

        # 绑定窗口拖拽（移动）功能
        self.root.bind('<Button-1>', self.start_drag)
        self.root.bind('<B1-Motion>', self.on_drag)

        # 绑定窗口调整大小功能（右下角拖拽）
        self.root.bind('<Button-3>', self.start_resize)  # 右键开始调整大小
        self.root.bind('<B3-Motion>', self.on_resize)  # 右键拖动调整大小
        self.root.bind('<ButtonRelease-3>', self.stop_resize)  # 释放右键停止调整

        # 启动键盘监听线程
        self.key_listener = keyboard.Listener(on_press=self.on_key_press)
        self.key_listener.start()

    def start_drag(self, event):
        """记录拖拽（移动窗口）起始位置"""
        if not self.resizing:  # 仅在非调整大小时允许移动
            self.drag_x = event.x
            self.drag_y = event.y

    def on_drag(self, event):
        """拖拽调整窗口位置"""
        if not self.resizing:
            x = self.root.winfo_pointerx() - self.drag_x
            y = self.root.winfo_pointery() - self.drag_y
            self.root.geometry(f'+{x}+{y}')

    def start_resize(self, event):
        """记录调整大小的起始位置"""
        self.resizing = True
        self.resize_start_x = self.root.winfo_pointerx()
        self.resize_start_y = self.root.winfo_pointery()
        self.current_width = self.root.winfo_width()
        self.current_height = self.root.winfo_height()

    def on_resize(self, event):
        """拖拽调整窗口大小"""
        if self.resizing:
            # 计算新的宽高
            new_width = self.current_width + (self.root.winfo_pointerx() - self.resize_start_x)
            new_height = self.current_height + (self.root.winfo_pointery() - self.resize_start_y)

            # 限制最小尺寸
            new_width = max(self.min_width, new_width)
            new_height = max(self.min_height, new_height)

            # 更新窗口大小
            self.root.geometry(f'{int(new_width)}x{int(new_height)}')

    def stop_resize(self, event):
        """停止调整大小"""
        self.resizing = False

    def on_key_press(self, key):
        """监听键盘按键，按1启动倒计时"""
        try:
            if key.char == '1' and not self.is_running:
                self.is_running = True
                # 启动倒计时线程（避免阻塞GUI）
                countdown_thread = threading.Thread(target=self.run_countdown)
                countdown_thread.daemon = True
                countdown_thread.start()
        except AttributeError:
            pass  # 忽略非字符按键

    def run_countdown(self):
        """倒计时核心逻辑"""
        remaining = self.countdown_seconds
        while remaining >= 0 and self.is_running:
            # 格式化时间为 分:秒
            mins = remaining // 60
            secs = remaining % 60
            time_str = f'{mins:02d}:{secs:02d}'

            # 更新标签显示（线程安全的GUI更新）
            self.root.after(0, self.count_label.config, {'text': time_str, 'fg': '#FFFFFF'})

            remaining -= 1
            time.sleep(1)

        # 倒计时结束：退出PPT放映（模拟ESC键）
        if self.is_running:
            pyautogui.press('esc')  # 按ESC退出PPT放映
            self.root.after(0, self.root.destroy)  # 关闭倒计时窗口

    def stop(self):
        """停止监听和倒计时"""
        self.is_running = False
        self.key_listener.stop()
        self.root.destroy()


if __name__ == '__main__':
    # 禁用pyautogui的失败安全（避免鼠标移到左上角触发退出）
    pyautogui.FAILSAFE = False

    # 创建主窗口
    root = tk.Tk()
    app = PPTCountdown(root)

    # 主循环
    try:
        root.mainloop()
    except KeyboardInterrupt:
        app.stop()