from __future__ import annotations

import threading
from pathlib import Path
from typing import Optional

from PIL import Image, ImageTk, ImageColor
import tkinter as tk
from tkinter import ttk, filedialog, colorchooser, messagebox

from matting_core import PortraitMattingEngine, composite_with_background


APP_TITLE = "离线人物抠图换背景工具"
PRESET_COLORS = {
    "红色": "#FF0000",
    "蓝色": "#0066FF",
    "白色": "#FFFFFF",
}


class BackgroundReplacerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1180x760")
        self.minsize(1050, 680)
        self.configure(bg="#F4F6FB")

        self.engine = PortraitMattingEngine()
        self.input_image: Optional[Image.Image] = None
        self.input_path: Optional[Path] = None
        self.bg_image: Optional[Image.Image] = None
        self.bg_image_path: Optional[Path] = None
        self.alpha: Optional[Image.Image] = None
        self.result_image: Optional[Image.Image] = None

        self.model_var = tk.StringVar(value="MODNet")
        self.bg_mode_var = tk.StringVar(value="color")
        self.color_var = tk.StringVar(value="#FFFFFF")
        self.status_var = tk.StringVar(value="请先导入一张人物照片。")

        self._build_style()
        self._build_ui()

    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#F4F6FB")
        style.configure("Card.TFrame", background="#FFFFFF", relief="flat")
        style.configure("TLabel", background="#F4F6FB", foreground="#1F2937", font=("Arial", 11))
        style.configure("Card.TLabel", background="#FFFFFF", foreground="#1F2937", font=("Arial", 11))
        style.configure("Title.TLabel", background="#F4F6FB", foreground="#111827", font=("Arial", 20, "bold"))
        style.configure("Hint.TLabel", background="#F4F6FB", foreground="#6B7280", font=("Arial", 10))
        style.configure("Primary.TButton", font=("Arial", 11, "bold"), padding=10)
        style.configure("TButton", font=("Arial", 10), padding=8)
        style.configure("TRadiobutton", background="#FFFFFF", foreground="#1F2937", font=("Arial", 10))
        style.configure("TCombobox", padding=6)

    def _build_ui(self):
        root = ttk.Frame(self, padding=20)
        root.pack(fill="both", expand=True)

        header = ttk.Frame(root)
        header.pack(fill="x", pady=(0, 16))
        ttk.Label(header, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="本软件使用本地 U²-Net / MODNet 模型，不上传图片、不依赖网络，支持证件照红蓝白背景、自定义颜色和上传背景图。",
            style="Hint.TLabel",
        ).pack(anchor="w", pady=(6, 0))

        body = ttk.Frame(root)
        body.pack(fill="both", expand=True)

        control = ttk.Frame(body, style="Card.TFrame", padding=18)
        control.pack(side="left", fill="y", padx=(0, 16))
        control.configure(width=330)
        control.pack_propagate(False)

        preview = ttk.Frame(body)
        preview.pack(side="left", fill="both", expand=True)

        self._build_controls(control)
        self._build_previews(preview)

        footer = ttk.Frame(root)
        footer.pack(fill="x", pady=(14, 0))
        ttk.Label(footer, textvariable=self.status_var, style="Hint.TLabel").pack(side="left")

    def _build_controls(self, parent):
        ttk.Label(parent, text="一、导入照片", style="Card.TLabel", font=("Arial", 12, "bold")).pack(anchor="w")
        ttk.Button(parent, text="选择人物照片", command=self.choose_input, style="Primary.TButton").pack(fill="x", pady=(10, 20))

        ttk.Label(parent, text="二、抠图模型", style="Card.TLabel", font=("Arial", 12, "bold")).pack(anchor="w")
        model_box = ttk.Combobox(parent, textvariable=self.model_var, values=["MODNet", "U2NET"], state="readonly")
        model_box.pack(fill="x", pady=(10, 6))
        ttk.Label(parent, text="MODNet 更适合人像细节；U²-Net 更适合通用显著目标。", style="Card.TLabel", foreground="#6B7280", wraplength=290).pack(anchor="w", pady=(0, 18))

        ttk.Label(parent, text="三、背景设置", style="Card.TLabel", font=("Arial", 12, "bold")).pack(anchor="w")
        ttk.Radiobutton(parent, text="颜色背景", variable=self.bg_mode_var, value="color", command=self.update_bg_mode).pack(anchor="w", pady=(8, 2))
        ttk.Radiobutton(parent, text="上传背景图片", variable=self.bg_mode_var, value="image", command=self.update_bg_mode).pack(anchor="w", pady=(2, 8))

        preset_frame = ttk.Frame(parent, style="Card.TFrame")
        preset_frame.pack(fill="x", pady=(6, 8))
        for name, color in PRESET_COLORS.items():
            ttk.Button(preset_frame, text=name, command=lambda c=color: self.set_color(c)).pack(side="left", expand=True, fill="x", padx=2)

        color_row = ttk.Frame(parent, style="Card.TFrame")
        color_row.pack(fill="x", pady=(4, 8))
        self.color_preview = tk.Canvas(color_row, width=42, height=30, bg=self.color_var.get(), highlightthickness=1, highlightbackground="#D1D5DB")
        self.color_preview.pack(side="left", padx=(0, 8))
        ttk.Button(color_row, text="自定义颜色", command=self.choose_color).pack(side="left", fill="x", expand=True)

        ttk.Button(parent, text="选择背景图片", command=self.choose_background).pack(fill="x", pady=(0, 18))

        ttk.Label(parent, text="四、生成与保存", style="Card.TLabel", font=("Arial", 12, "bold")).pack(anchor="w")
        ttk.Button(parent, text="开始识别并换背景", command=self.start_process, style="Primary.TButton").pack(fill="x", pady=(10, 8))
        ttk.Button(parent, text="保存结果图片", command=self.save_result).pack(fill="x", pady=(0, 8))
        ttk.Button(parent, text="保存透明PNG", command=self.save_transparent_png).pack(fill="x")

        ttk.Separator(parent).pack(fill="x", pady=18)
        ttk.Label(
            parent,
            text="离线说明：首次运行已随程序携带模型文件；处理过程只在电脑本地完成。",
            style="Card.TLabel",
            foreground="#4B5563",
            wraplength=290,
        ).pack(anchor="w")

    def _build_previews(self, parent):
        top = ttk.Frame(parent)
        top.pack(fill="both", expand=True)
        left_card = ttk.Frame(top, style="Card.TFrame", padding=14)
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right_card = ttk.Frame(top, style="Card.TFrame", padding=14)
        right_card.pack(side="left", fill="both", expand=True, padx=(8, 0))

        ttk.Label(left_card, text="原图预览", style="Card.TLabel", font=("Arial", 12, "bold")).pack(anchor="w")
        self.input_canvas = tk.Label(left_card, bg="#EEF2F7", text="未导入图片", fg="#6B7280")
        self.input_canvas.pack(fill="both", expand=True, pady=(10, 0))

        ttk.Label(right_card, text="结果预览", style="Card.TLabel", font=("Arial", 12, "bold")).pack(anchor="w")
        self.result_canvas = tk.Label(right_card, bg="#EEF2F7", text="等待生成", fg="#6B7280")
        self.result_canvas.pack(fill="both", expand=True, pady=(10, 0))

    def choose_input(self):
        path = filedialog.askopenfilename(
            title="选择人物照片",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp *.webp"), ("所有文件", "*.*")],
        )
        if not path:
            return
        try:
            self.input_path = Path(path)
            self.input_image = Image.open(path).convert("RGB")
            self.alpha = None
            self.result_image = None
            self.show_image(self.input_canvas, self.input_image)
            self.result_canvas.configure(image="", text="等待生成")
            self.status_var.set(f"已导入：{self.input_path.name}")
        except Exception as exc:
            messagebox.showerror("导入失败", str(exc))

    def choose_background(self):
        path = filedialog.askopenfilename(
            title="选择背景图片",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp *.webp"), ("所有文件", "*.*")],
        )
        if not path:
            return
        try:
            self.bg_image_path = Path(path)
            self.bg_image = Image.open(path).convert("RGB")
            self.bg_mode_var.set("image")
            self.status_var.set(f"已选择背景图片：{self.bg_image_path.name}")
        except Exception as exc:
            messagebox.showerror("背景图片导入失败", str(exc))

    def choose_color(self):
        color = colorchooser.askcolor(title="选择自定义背景颜色", initialcolor=self.color_var.get())
        if color and color[1]:
            self.set_color(color[1])

    def set_color(self, color: str):
        self.color_var.set(color)
        self.color_preview.configure(bg=color)
        self.bg_mode_var.set("color")
        self.status_var.set(f"已设置背景颜色：{color}")

    def update_bg_mode(self):
        if self.bg_mode_var.get() == "image" and self.bg_image is None:
            self.status_var.set("请选择一张背景图片，或切换为颜色背景。")
        else:
            self.status_var.set("背景设置已更新。")

    def start_process(self):
        if self.input_image is None:
            messagebox.showwarning("缺少图片", "请先选择一张人物照片。")
            return
        if self.bg_mode_var.get() == "image" and self.bg_image is None:
            messagebox.showwarning("缺少背景图片", "你选择了上传背景图片模式，请先选择背景图片。")
            return
        self.status_var.set("正在识别人物并替换背景，请稍候……")
        threading.Thread(target=self._process_worker, daemon=True).start()

    def _process_worker(self):
        try:
            model = self.model_var.get()
            alpha = self.engine.predict_alpha(self.input_image, model_name=model, refine=True)
            bg = self.bg_image if self.bg_mode_var.get() == "image" else self.color_var.get()
            result = composite_with_background(self.input_image, alpha, bg)
            self.alpha = alpha
            self.result_image = result
            self.after(0, lambda: self._on_process_done(model))
        except Exception as exc:
            self.after(0, lambda: messagebox.showerror("处理失败", str(exc)))
            self.after(0, lambda: self.status_var.set("处理失败，请检查模型文件和输入图片。"))

    def _on_process_done(self, model: str):
        self.show_image(self.result_canvas, self.result_image)
        self.status_var.set(f"处理完成，使用模型：{model}。可以保存结果图片。")

    def save_result(self):
        if self.result_image is None:
            messagebox.showwarning("没有结果", "请先生成结果图片。")
            return
        path = filedialog.asksaveasfilename(
            title="保存结果图片",
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png"), ("JPEG 图片", "*.jpg"), ("所有文件", "*.*")],
        )
        if not path:
            return
        self.result_image.save(path)
        self.status_var.set(f"结果已保存：{path}")

    def save_transparent_png(self):
        if self.input_image is None or self.alpha is None:
            messagebox.showwarning("没有透明图", "请先生成抠图结果。")
            return
        path = filedialog.asksaveasfilename(
            title="保存透明PNG",
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png")],
        )
        if not path:
            return
        rgba = self.input_image.convert("RGBA")
        rgba.putalpha(self.alpha)
        rgba.save(path)
        self.status_var.set(f"透明PNG已保存：{path}")

    def show_image(self, label: tk.Label, image: Image.Image):
        label.update_idletasks()
        max_w = max(260, label.winfo_width() - 20)
        max_h = max(260, label.winfo_height() - 20)
        img = image.copy()
        img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        label.configure(image=photo, text="")
        label.image = photo


if __name__ == "__main__":
    app = BackgroundReplacerApp()
    app.mainloop()
