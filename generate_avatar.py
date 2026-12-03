#!/usr/bin/env python3
"""生成纯色文字头像。"""
from __future__ import annotations

import argparse
import os
import platform
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

MAX_CHARACTERS = 8


def find_font() -> Path:
    system = platform.system()
    if system == "Darwin":
        roots = (Path("/System/Library"),)
        patterns = (
            "Fonts/PingFang.ttc",
            "AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc",
            "Fonts/STHeiti Medium.ttc",
        )
    elif system == "Windows":
        roots = (Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",)
        patterns = ("msyh.ttc", "msyh.ttf", "simhei.ttf")
    else:
        roots = (
            Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
            Path.home() / ".local/share/fonts", Path.home() / ".fonts",
        )
        patterns = (
            "**/NotoSansCJK-Regular.ttc", "**/NotoSansCJKsc-Regular.otf",
            "**/NotoSansCJKsc-VF.otf", "**/wqy-zenhei.ttc",
        )
    for pattern in patterns:
        for root in roots:
            for candidate in sorted(root.glob(pattern)):
                try:
                    ImageFont.truetype(str(candidate), 12)
                except OSError:
                    continue
                return candidate
    raise ValueError("未找到可用的中文字体，请安装中文字体或用 --font 指定字体文件。")


def font_face_index(path: Path) -> int:
    """从苹方字库中按名称选取简体半粗字形，兼容不同的字库顺序。"""
    if path.name.casefold() != "pingfang.ttc":
        return 0
    index = 0
    while True:
        try:
            face = ImageFont.truetype(str(path), 12, index=index)
        except OSError:
            return 0
        if face.getname() == ("PingFang SC", "Semibold"):
            return index
        index += 1


def generate_avatar(
    text: str,
    output: str | Path = "avatar.png",
    size: int = 512,
    bg: str = "#20C770",
    color: str = "#FFFFFF",
    font: str | Path | None = None,
) -> Path:
    """保存 PNG 头像并返回绝对路径。"""
    input_lines = text.replace(r"\n", "\n").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    rows = []
    remaining = MAX_CHARACTERS
    for line in input_lines:
        row = "".join(line.split())[:remaining]
        if row:
            rows.append(row)
            remaining -= len(row)
        if remaining == 0:
            break
    if not rows:
        raise ValueError("头像文字不能为空或全为空白。")
    if len(input_lines) > 1:
        font_percent = min(60, 85 // max(map(len, rows)))
    else:
        characters = rows[0]
        length = len(characters)
        split_at = 2 if length == 4 else max(3, (length + 1) // 2)
        rows = [characters[:split_at], characters[split_at:]]
        font_percent = (60, 39, 28, 37, 28, 28, 21, 21)[length - 1]
    if type(size) is not int or size <= 0:
        raise ValueError("图片尺寸必须是正整数。")

    colors = []
    for label, value in (("背景颜色", bg), ("文字颜色", color)):
        try:
            colors.append(ImageColor.getcolor(value, "RGB"))
        except ValueError as error:
            raise ValueError(f"{label}无效：{value!r}。") from error
    background, foreground = colors

    font_path = Path(font).expanduser() if font is not None else find_font()
    if not font_path.is_file():
        raise ValueError(f"字体文件不存在：{font_path}")

    face_index = font_face_index(font_path)
    lines = "\n".join(filter(None, rows))
    image = Image.new("RGB", (size, size), background)
    draw = ImageDraw.Draw(image)
    limit = size * 85 // 100
    # 按字数选择起始字号，再用文字边界约束宽高。
    font_size = max(1, size * font_percent // 100)
    while font_size > 0:
        try:
            face = ImageFont.truetype(str(font_path), font_size, index=face_index)
        except OSError as error:
            raise ValueError(f"无法加载字体文件：{font_path}") from error
        spacing = max(1, font_size // 8)
        left, top, right, bottom = draw.multiline_textbbox(
            (0, 0), lines, font=face, spacing=spacing, align="center"
        )
        width, height = right - left, bottom - top
        if 0 < width <= limit and 0 < height <= limit:
            break
        font_size -= 1
    else:
        raise ValueError("图片尺寸太小，无法在指定边距内绘制文字。")

    position = ((size - width) / 2 - left, (size - height) / 2 - top)
    draw.multiline_text(position, lines, fill=foreground, font=face, spacing=spacing, align="center")
    output_path = Path(output).expanduser().absolute()
    image.save(output_path, format="PNG")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="生成纯色文字头像（PNG）。")
    parser.add_argument("text", help=rf"头像文字，最多保留 {MAX_CHARACTERS} 个字符，可用 \n 手动换行")
    parser.add_argument("-o", "--output", default="avatar.png", help="输出文件路径（默认 avatar.png）")
    parser.add_argument("-s", "--size", type=int, default=512, help="正方形图片边长（默认 512）")
    parser.add_argument("-b", "--bg", default="#20C770", help="背景颜色（默认 #20C770）")
    parser.add_argument("-c", "--color", default="#FFFFFF", help="文字颜色（默认 #FFFFFF）")
    parser.add_argument("-f", "--font", help="自定义字体文件路径")
    args = parser.parse_args()
    try:
        path = generate_avatar(args.text, args.output, args.size, args.bg, args.color, args.font)
    except (ValueError, OSError, OverflowError) as error:
        parser.error(str(error))
    print(path)


if __name__ == "__main__":
    main()
