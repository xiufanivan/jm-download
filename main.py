import tkinter as tk
from tkinter import messagebox, ttk
import threading
import jmcomic
import sys
import os


def resource_path(relative_path):
    """获取 PyInstaller 打包后的资源文件真实路径"""
    try:
        # PyInstaller 临时目录
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class JmComicDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("JMComic 下载器")
        self.root.geometry("400x250")
        self.root.resizable(False, False)

        # 设置窗口图标
        icon_path = resource_path("icon.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)

        # 👇 先构建界面，再居中（否则宽高为0）
        self.create_widgets()
        self.center_window()

    def create_widgets(self):
        """创建所有 GUI 控件"""
        # 标签
        label = ttk.Label(self.root, text="请输入禁漫 ID：", font=("Arial", 12))
        label.pack(pady=20)

        # 输入框
        self.album_id_var = tk.StringVar()
        entry = ttk.Entry(self.root, textvariable=self.album_id_var, width=30, font=("Arial", 12))
        entry.pack(pady=10)
        entry.focus()

        # 按钮
        download_btn = ttk.Button(self.root, text="开始下载", command=self.start_download)
        download_btn.pack(pady=20)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(self.root, textvariable=self.status_var, foreground="gray")
        status_label.pack(side="bottom", pady=10)

    def center_window(self):
        """将窗口居中显示在屏幕中央"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def start_download(self):
        album_id = self.album_id_var.get().strip()
        if not album_id.isdigit():
            messagebox.showerror("输入错误", "请输入有效的禁漫 ID！")
            return

        thread = threading.Thread(target=self.download_task, args=(album_id,), daemon=True)
        thread.start()

    def download_task(self, album_id):
        try:
            self.update_status("正在加载配置...")
            config_path = resource_path('option.yml')  # ✅ 关键：兼容打包
            option = jmcomic.create_option_by_file(config_path)

            self.update_status(f"开始下载漫画 {album_id}...")
            jmcomic.download_album(album_id, option=option)

            self.update_status("下载完成！")
            self.show_message("成功", f"漫画 {album_id} 下载完成！")
        except Exception as e:
            error_msg = str(e)
            self.update_status("下载失败")
            self.show_message("错误", f"下载失败：\n{error_msg}")

    def update_status(self, msg):
        self.root.after(0, lambda: self.status_var.set(msg))

    def show_message(self, title, msg):
        self.root.after(0, lambda: messagebox.showinfo(title, msg))


if __name__ == "__main__":
    root = tk.Tk()
    app = JmComicDownloaderApp(root)
    root.mainloop()
