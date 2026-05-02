from __future__ import annotations

import argparse
from pathlib import Path

from matting_core import process_image


def main() -> None:
    parser = argparse.ArgumentParser(description="离线人物抠图与背景替换工具")
    parser.add_argument("input", help="输入图片路径")
    parser.add_argument("output", help="输出图片路径")
    parser.add_argument("--model", default="MODNet", choices=["MODNet", "U2NET"], help="抠图模型")
    parser.add_argument("--background-type", default="color", choices=["color", "image"], help="背景类型")
    parser.add_argument("--color", default="#FFFFFF", help="颜色背景，例如 #FFFFFF、red、blue")
    parser.add_argument("--background-image", default=None, help="背景图片路径")
    parser.add_argument("--alpha", default=None, help="可选：保存alpha蒙版路径")
    args = parser.parse_args()

    out = process_image(
        input_path=args.input,
        output_path=args.output,
        model_name=args.model,
        background_type=args.background_type,
        color=args.color,
        background_image_path=args.background_image,
        save_alpha_path=args.alpha,
    )
    print(f"处理完成：{Path(out).resolve()}")


if __name__ == "__main__":
    main()
