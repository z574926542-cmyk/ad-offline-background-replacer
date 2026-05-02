#!/usr/bin/env python3
"""Download ONNX model files required by OfflineBackgroundReplacer.

The repository intentionally does not commit large .onnx files. Run this script
once before local execution or packaging. After the files are downloaded into
models/, the application can run fully offline.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from urllib.request import urlopen, Request

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"

MODELS = {
    "modnet.onnx": {
        "url": "https://huggingface.co/onnx-community/modnet-webnn/resolve/main/onnx/model.onnx?download=true",
        "min_size": 20 * 1024 * 1024,
    },
    "u2net.onnx": {
        "url": "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx",
        "min_size": 150 * 1024 * 1024,
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    request = Request(url, headers={"User-Agent": "OfflineBackgroundReplacer/1.0"})
    with urlopen(request, timeout=120) as response, tmp.open("wb") as f:
        total = response.headers.get("Content-Length")
        total_int = int(total) if total and total.isdigit() else None
        downloaded = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
            downloaded += len(chunk)
            if total_int:
                pct = downloaded * 100 / total_int
                print(f"\r{dest.name}: {downloaded / 1024 / 1024:.1f} MB / {total_int / 1024 / 1024:.1f} MB ({pct:.1f}%)", end="")
            else:
                print(f"\r{dest.name}: {downloaded / 1024 / 1024:.1f} MB", end="")
        print()
    tmp.replace(dest)


def main() -> int:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, meta in MODELS.items():
        dest = MODEL_DIR / name
        if dest.exists() and dest.stat().st_size >= meta["min_size"]:
            print(f"已存在: {dest} ({dest.stat().st_size / 1024 / 1024:.1f} MB, sha256={sha256_file(dest)[:16]}...)")
            continue
        print(f"下载: {name}")
        download(meta["url"], dest)
        if dest.stat().st_size < meta["min_size"]:
            raise RuntimeError(f"{name} 下载后大小异常，请检查网络或模型源。")
        print(f"完成: {dest} ({dest.stat().st_size / 1024 / 1024:.1f} MB, sha256={sha256_file(dest)[:16]}...)")
    print("模型准备完成。现在可以离线运行 python app.py 或执行打包命令。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
