"""MarkItDown Drop — a small Japanese desktop frontend for MarkItDown."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from converter import Cancelled, convert_file


class Application:
    def __init__(self, root: tk.Tk, drag_drop: bool = False):
        self.root = root
        self.paths: dict[str, Path] = {}
        self.outputs: dict[str, Path] = {}
        self.events: queue.Queue = queue.Queue()
        self.cancel = threading.Event()
        self.busy = False
        self.closing = False
        self.destination = tk.StringVar()
        self.save_images = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="ファイルを追加してください")
        root.title("MarkItDown Drop")
        root.geometry("960x850")
        root.minsize(780, 800)
        root.configure(bg="#f3f6fa")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#f3f6fa")
        style.configure("TLabel", background="#f3f6fa", font=("Yu Gothic UI", 10))
        style.configure("TButton", font=("Yu Gothic UI", 10), padding=(12, 7))
        style.configure("Title.TLabel", font=("Segoe UI", 25, "bold"), foreground="#123550")
        style.configure("Accent.TButton", background="#146c94", foreground="white")
        style.map("Accent.TButton", background=[("active", "#105777"), ("disabled", "#b4c1cc")])
        style.configure("Treeview", rowheight=30, font=("Yu Gothic UI", 10))
        frame = ttk.Frame(root, padding=24)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="MarkItDown Drop", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="ファイルを Markdown に。まとめて、かんたんに。", foreground="#526579").pack(anchor="w", pady=(4, 18))
        self.drop = tk.Label(frame, text="ここにファイルをドラッグ＆ドロップ\nまたは「ファイルを追加」から選択",
                             font=("Yu Gothic UI", 13), bg="#e6f1f7", fg="#155d7b", pady=24,
                             relief="solid", bd=1)
        self.drop.pack(fill="x")
        if not drag_drop:
            self.drop.configure(text="「ファイルを追加」から選択してください\nD&Dを使うには tkinterdnd2 をインストールしてください")
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=12)
        self.add_button = ttk.Button(buttons, text="＋ ファイルを追加", command=self.choose_files)
        self.add_button.pack(side="left")
        self.remove_button = ttk.Button(buttons, text="選択を削除", command=self.remove)
        self.remove_button.pack(side="left", padx=8)
        self.clear_button = ttk.Button(buttons, text="一覧をクリア", command=self.clear)
        self.clear_button.pack(side="left")
        table = ttk.Frame(frame)
        table.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table, columns=("file", "state", "output"), show="headings", height=5)
        for column, title, width in (("file", "ファイル", 310), ("state", "状態", 100), ("output", "保存先", 360)):
            self.tree.heading(column, text=title)
            self.tree.column(column, width=width, minwidth=80)
        scroll = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.show_detail)
        self.tree.bind("<Double-1>", self.open_output)
        if drag_drop:
            from tkinterdnd2 import DND_FILES
            for widget in (self.drop, self.tree):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", self.on_drop)
        folder = ttk.Frame(frame)
        folder.pack(fill="x", pady=(16, 8))
        ttk.Label(folder, text="保存先").pack(side="left")
        self.folder_entry = ttk.Entry(folder, textvariable=self.destination)
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.folder_button = ttk.Button(folder, text="選択…", command=self.choose_folder)
        self.folder_button.pack(side="left")
        self.reset_button = ttk.Button(folder, text="元と同じ場所", command=lambda: self.destination.set(""))
        self.reset_button.pack(side="left", padx=(8, 0))
        ttk.Label(frame, text="空欄なら元ファイルと同じ場所。同名の.mdがある場合は (2)、(3)… を付けて保存。", foreground="#526579").pack(anchor="w")
        self.images_check = ttk.Checkbutton(frame, text="PDFの画像も保存（専用フォルダー＋Markdown末尾にページ別の画像リンク）", variable=self.save_images)
        self.images_check.pack(anchor="w", pady=(10, 0))
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=(16, 10))
        self.start_button = ttk.Button(actions, text="Markdown に変換", style="Accent.TButton", command=self.start)
        self.start_button.pack(side="left")
        self.stop_button = ttk.Button(actions, text="停止", command=self.stop, state="disabled")
        self.stop_button.pack(side="left", padx=8)
        ttk.Button(actions, text="保存フォルダーを開く", command=self.open_output).pack(side="right")
        self.progress = ttk.Progressbar(frame, mode="determinate")
        self.progress.pack(fill="x")
        ttk.Label(frame, textvariable=self.status).pack(anchor="w", pady=6)
        self.detail = tk.Text(frame, height=4, wrap="word", font=("Yu Gothic UI", 9), bg="#ffffff", relief="flat", state="disabled")
        self.detail.pack(fill="x")
        self.details: dict[str, str] = {}
        self.controls = (self.add_button, self.remove_button, self.clear_button, self.folder_entry,
                         self.folder_button, self.reset_button, self.start_button, self.images_check)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.after(100, self.poll)

    def on_drop(self, event):
        self.add_files(self.root.tk.splitlist(event.data))
        return "copy"

    def add_files(self, files):
        if self.busy:
            return
        rejected = 0
        for name in files:
            path = Path(name).resolve()
            if not path.is_file():
                rejected += 1
                continue
            if path in self.paths.values():
                continue
            item = self.tree.insert("", "end", values=(path.name, "待機", ""))
            self.paths[item] = path
            self.details[item] = str(path)
        self.status.set(f"{len(self.paths)} ファイル" + (f" ／ フォルダー・存在しないファイル {rejected} 件は追加できません" if rejected else ""))

    def choose_files(self):
        self.add_files(filedialog.askopenfilenames(title="変換するファイルを選択"))

    def choose_folder(self):
        folder = filedialog.askdirectory(title="Markdownの保存先")
        if folder:
            self.destination.set(folder)

    def remove(self):
        if self.busy:
            return
        for item in self.tree.selection():
            self.paths.pop(item, None)
            self.outputs.pop(item, None)
            self.details.pop(item, None)
            self.tree.delete(item)
        self.status.set(f"{len(self.paths)} ファイル")

    def clear(self):
        if not self.busy:
            self.tree.selection_set(self.tree.get_children())
            self.remove()

    def show_detail(self, event=None):
        selected = self.tree.selection()
        text = self.details.get(selected[0], "") if selected else ""
        self.detail.configure(state="normal")
        self.detail.delete("1.0", "end")
        self.detail.insert("end", text)
        self.detail.configure(state="disabled")

    def start(self):
        if self.busy:
            return
        jobs = [(item, path) for item, path in self.paths.items() if item not in self.outputs]
        if not jobs:
            messagebox.showinfo("MarkItDown Drop", "未変換のファイルを追加してください。", parent=self.root)
            return
        if importlib.util.find_spec("markitdown") is None:
            messagebox.showerror("MarkItDownがありません", "このPython環境にMarkItDownをインストールしてください。\npython -m pip install -r requirements.txt", parent=self.root)
            return
        folder_text = self.destination.get().strip()
        folder = Path(folder_text).expanduser() if folder_text else None
        self.busy = True
        self.completed = 0
        self.cancel.clear()
        self.progress.configure(maximum=len(jobs), value=0)
        for item, _ in jobs:
            self.tree.set(item, "state", "待機")
        for control in self.controls:
            control.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.status.set("変換を開始しています…")
        threading.Thread(target=self.worker, args=(jobs, folder, self.save_images.get()), daemon=True).start()

    def worker(self, jobs, folder, save_images):
        succeeded = failed = 0
        for item, path in jobs:
            if self.cancel.is_set():
                break
            self.events.put(("running", item))
            try:
                output = convert_file(path, folder, self.cancel, save_images=save_images)
                succeeded += 1
                self.events.put(("success", item, output))
            except Cancelled:
                self.events.put(("cancelled", item))
                break
            except Exception as error:
                failed += 1
                self.events.put(("error", item, str(error)))
        self.events.put(("done", succeeded, failed, self.cancel.is_set()))

    def poll(self):
        try:
            while True:
                event = self.events.get_nowait()
                kind, item, *rest = event
                if kind == "done":
                    failed, stopped = rest
                    self.busy = False
                    for control in self.controls:
                        control.configure(state="normal")
                    self.stop_button.configure(state="disabled")
                    self.status.set(f"{'停止' if stopped else '完了'}：成功 {item} 件 ／ エラー {failed} 件")
                    if self.closing:
                        self.root.destroy()
                        return
                elif kind == "running":
                    self.tree.set(item, "state", "変換中…")
                    self.status.set(f"変換中：{self.paths[item].name}")
                elif kind == "cancelled":
                    self.tree.set(item, "state", "停止")
                elif kind in ("success", "error"):
                    self.completed += 1
                    self.progress.configure(value=self.completed)
                    if kind == "success":
                        self.outputs[item] = rest[0]
                        self.tree.set(item, "state", "完了")
                        self.tree.set(item, "output", str(rest[0]))
                        self.details[item] = f"入力: {self.paths[item]}\n保存先: {rest[0]}"
                    else:
                        self.tree.set(item, "state", "エラー")
                        self.details[item] = f"{self.paths[item]}\n{rest[0]}"
                    self.tree.selection_set(item)
                    self.show_detail()
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def stop(self):
        self.cancel.set()
        self.stop_button.configure(state="disabled")
        self.status.set("停止しています…")

    def close(self):
        if self.busy:
            self.closing = True
            self.stop()
        else:
            self.root.destroy()

    def open_output(self, event=None):
        selected = self.tree.selection()
        path = self.outputs.get(selected[0]) if selected else None
        if path is None and self.outputs:
            path = next(reversed(self.outputs.values()))
        if path is None:
            messagebox.showinfo("保存先", "変換完了後に保存フォルダーを開けます。", parent=self.root)
            return
        try:
            if sys.platform == "win32":
                os.startfile(str(path.parent))
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path.parent)])
        except OSError as error:
            messagebox.showerror("フォルダーを開けません", str(error), parent=self.root)


def create_root():
    root = tk.Tk()
    try:
        from tkinterdnd2 import TkinterDnD
        TkinterDnD.require(root)
        drag_drop = True
    except (ImportError, tk.TclError, RuntimeError):
        drag_drop = False
    return root, drag_drop


def main():
    root, drag_drop = create_root()
    app = Application(root, drag_drop)
    app.add_files(sys.argv[1:])
    root.mainloop()


if __name__ == "__main__":
    main()
