from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional, Tuple, Union

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageColor, ImageFilter


def _resource_base_dir() -> Path:
    """返回资源目录，兼容源码运行和 PyInstaller 打包后的 .app/.exe。"""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent


BASE_DIR = _resource_base_dir()
MODELS_DIR = BASE_DIR / "models"


class ModelNotFoundError(FileNotFoundError):
    pass


class PortraitMattingEngine:
    """本地人物抠图推理引擎。

    支持两个离线 ONNX 模型：
    - U2NET：显著目标/人物分割，边缘相对稳健，速度较慢。
    - MODNET：实时肖像抠图，头发等细节通常更自然，适合人像证件照/半身照。
    """

    def __init__(self, models_dir: Union[str, Path] = MODELS_DIR):
        self.models_dir = Path(models_dir)
        self._sessions: dict[str, ort.InferenceSession] = {}

    def _model_path(self, model_name: str) -> Path:
        model_name = model_name.lower().strip()
        if model_name in {"u2net", "u²-net", "u2-net"}:
            return self.models_dir / "u2net.onnx"
        if model_name in {"modnet", "mod-net"}:
            return self.models_dir / "modnet.onnx"
        raise ValueError(f"不支持的模型：{model_name}")

    def _session(self, model_name: str) -> ort.InferenceSession:
        key = "modnet" if "mod" in model_name.lower() else "u2net"
        if key not in self._sessions:
            model_path = self._model_path(key)
            if not model_path.exists():
                raise ModelNotFoundError(f"模型文件不存在：{model_path}")
            self._sessions[key] = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
        return self._sessions[key]

    @staticmethod
    def _pil_to_rgb_np(image: Image.Image) -> np.ndarray:
        return np.array(image.convert("RGB"))

    @staticmethod
    def _resize_keep_reasonable_for_modnet(width: int, height: int, max_side: int = 1024) -> Tuple[int, int]:
        scale = min(max_side / max(width, height), 1.0)
        new_w = max(32, int(round(width * scale / 32)) * 32)
        new_h = max(32, int(round(height * scale / 32)) * 32)
        return new_w, new_h

    def predict_alpha(self, image: Image.Image, model_name: str = "MODNet", refine: bool = True) -> Image.Image:
        """输出与原图等尺寸的灰度 alpha 蒙版。"""
        model_key = "modnet" if "mod" in model_name.lower() else "u2net"
        if model_key == "modnet":
            alpha = self._predict_modnet(image)
        else:
            alpha = self._predict_u2net(image)

        if refine:
            alpha = self._refine_alpha(alpha)
        return alpha

    def _predict_modnet(self, image: Image.Image) -> Image.Image:
        session = self._session("modnet")
        orig_w, orig_h = image.size
        in_w, in_h = self._resize_keep_reasonable_for_modnet(orig_w, orig_h)
        rgb = image.convert("RGB").resize((in_w, in_h), Image.Resampling.BILINEAR)
        arr = np.asarray(rgb).astype(np.float32)
        arr = (arr - 127.5) / 127.5
        tensor = arr.transpose(2, 0, 1)[None, :, :, :]
        output_name = session.get_outputs()[0].name
        input_name = session.get_inputs()[0].name
        pred = session.run([output_name], {input_name: tensor})[0][0, 0]
        pred = np.clip(pred, 0.0, 1.0)
        mask = Image.fromarray((pred * 255).astype(np.uint8), mode="L")
        return mask.resize((orig_w, orig_h), Image.Resampling.BILINEAR)

    def _predict_u2net(self, image: Image.Image) -> Image.Image:
        session = self._session("u2net")
        orig_w, orig_h = image.size
        rgb = image.convert("RGB").resize((320, 320), Image.Resampling.BILINEAR)
        arr = np.asarray(rgb).astype(np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        arr = (arr - mean) / std
        tensor = arr.transpose(2, 0, 1)[None, :, :, :].astype(np.float32)
        input_name = session.get_inputs()[0].name
        pred = session.run(None, {input_name: tensor})[0][0, 0]
        pred_min, pred_max = float(pred.min()), float(pred.max())
        if pred_max - pred_min > 1e-8:
            pred = (pred - pred_min) / (pred_max - pred_min)
        pred = np.clip(pred, 0.0, 1.0)
        mask = Image.fromarray((pred * 255).astype(np.uint8), mode="L")
        return mask.resize((orig_w, orig_h), Image.Resampling.BILINEAR)

    @staticmethod
    def _refine_alpha(alpha: Image.Image) -> Image.Image:
        """轻量后处理：中值滤波去噪 + 轻微高斯平滑边缘。"""
        return alpha.convert("L").filter(ImageFilter.MedianFilter(size=3)).filter(ImageFilter.GaussianBlur(radius=0.45))


def make_solid_background(size: Tuple[int, int], color: Union[str, Tuple[int, int, int]]) -> Image.Image:
    if isinstance(color, str):
        color = ImageColor.getrgb(color)
    return Image.new("RGB", size, color)


def fit_background_image(background: Image.Image, target_size: Tuple[int, int], mode: str = "cover") -> Image.Image:
    """将用户上传的背景图适配到目标尺寸。

    mode='cover'：等比填满并居中裁切；mode='contain'：等比完整显示并留白。
    """
    bg = background.convert("RGB")
    tw, th = target_size
    bw, bh = bg.size
    if mode == "contain":
        scale = min(tw / bw, th / bh)
        nw, nh = max(1, int(bw * scale)), max(1, int(bh * scale))
        resized = bg.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", target_size, "white")
        canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
        return canvas

    scale = max(tw / bw, th / bh)
    nw, nh = max(1, int(bw * scale)), max(1, int(bh * scale))
    resized = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return resized.crop((left, top, left + tw, top + th))


def composite_with_background(
    image: Image.Image,
    alpha: Image.Image,
    background: Union[Image.Image, str, Tuple[int, int, int]],
    background_fit: str = "cover",
) -> Image.Image:
    """将人物根据 alpha 蒙版合成到颜色或图片背景上。"""
    foreground = image.convert("RGB")
    alpha = alpha.convert("L").resize(foreground.size, Image.Resampling.BILINEAR)

    if isinstance(background, Image.Image):
        bg = fit_background_image(background, foreground.size, mode=background_fit)
    else:
        bg = make_solid_background(foreground.size, background)

    result = Image.composite(foreground, bg, alpha)
    return result.convert("RGB")


def process_image(
    input_path: Union[str, Path],
    output_path: Union[str, Path],
    model_name: str = "MODNet",
    background_type: str = "color",
    color: str = "#FFFFFF",
    background_image_path: Optional[Union[str, Path]] = None,
    save_alpha_path: Optional[Union[str, Path]] = None,
) -> Path:
    """命令式处理入口，便于界面和命令行复用。"""
    engine = PortraitMattingEngine()
    image = Image.open(input_path)
    alpha = engine.predict_alpha(image, model_name=model_name)
    if save_alpha_path:
        alpha.save(save_alpha_path)

    if background_type == "image":
        if not background_image_path:
            raise ValueError("background_type='image' 时必须提供 background_image_path")
        background = Image.open(background_image_path)
    else:
        background = color

    result = composite_with_background(image, alpha, background)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path)
    return output_path
