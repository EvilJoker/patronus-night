#!/usr/bin/env python3
"""把 preview/cover.png 右下角角标的版本号同步为 package.json 的版本。

由 tools/sync-version.mjs 在 npm version 钩子里自动调用，封面上的版本号
永远跟随包版本，不再写死。环境缺少 Pillow 时只提示、不阻断发版。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COVER = ROOT / "preview" / "cover.png"
PKG = ROOT / "package.json"

# 角标中版本号所在矩形（右边界紧邻「检查更新」按钮左侧）。
# 每次重绘都完整覆盖该区域，因此与上一版的版本号长度无关。
VERSION_BOX = (1304, 804, 1347, 827)
TEXT_COLOR = (125, 121, 116)
FONT_SIZE = 12
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/Library/Fonts/Arial.ttf",
]


def main() -> int:
    version = json.loads(PKG.read_text(encoding="utf-8"))["version"]
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("提示：未安装 Pillow，跳过封面版本号同步（pip install Pillow 后可启用）")
        return 0

    if not COVER.exists():
        print(f"提示：未找到 {COVER}，跳过封面版本号同步")
        return 0

    im = Image.open(COVER).convert("RGB")
    x0, y0, x1, y1 = VERSION_BOX

    # 用上下相邻行的像素做垂直插值，抹掉旧版本号并保留深色毛玻璃渐变
    top = [im.getpixel((x, y0 - 1)) for x in range(x0, x1)]
    bottom = [im.getpixel((x, y1)) for x in range(x0, x1)]
    height = y1 - y0
    for j, y in enumerate(range(y0, y1)):
        t = (j + 1) / (height + 1)
        for i, x in enumerate(range(x0, x1)):
            im.putpixel(
                (x, y),
                tuple(int(top[i][k] * (1 - t) + bottom[i][k] * t) for k in range(3)),
            )

    font = None
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            font = ImageFont.truetype(candidate, FONT_SIZE)
            break
    if font is None:
        font = ImageFont.load_default()

    draw = ImageDraw.Draw(im)
    text = f"v{version}"
    bbox = draw.textbbox((0, 0), text, font=font)
    draw.text((x0 + 4 - bbox[0], 807 - bbox[1]), text, font=font, fill=TEXT_COLOR)
    im.save(COVER, "PNG", optimize=True)
    print(f"封面版本号已同步：{text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
