#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由父库 foyege-malfoy-theme/tools/build.py 自动生成 —— 请勿手改。

唯一真源：父库 design/brand.json、design/palette.json、assets/wall-*.png。
本文件随 WorkBuddy 皮肤仓库一并分发，运行时零外部依赖（不读 /media/vdc）。
改资产时：在父库改 design/*.json → 跑 python3 tools/build.py --sync。
"""
VERSION = "0.1.1"
CREDIT_TITLE = "FOYEGE · 作者主页"
PKG = "dsh-theme-malfoy"
REGISTRY_LATEST = "https://registry.npmjs.org/dsh-theme-malfoy/latest"
PKG_URL = "https://www.npmjs.com/package/dsh-theme-malfoy"
RELEASES_URL = "https://github.com/EvilJoker/foyege-malfoy-theme/releases"

# WorkBuddy 适配包的 GitHub 仓库入口 + 点 Star 引导（心形按钮与 GitHub 行同 href）
GITHUB = {
    "label": "GitHub",
    "url": "github.com/EvilJoker/patronus-night",
    "href": "https://github.com/EvilJoker/patronus-night",
    "title": "EvilJoker/patronus-night · GitHub",
    "starText": "喜欢就点个 Star",
    "starTitle": "打开 GitHub 为「守护神·夜幕」点一个 Star"
}

SOCIALS = [
    ("B站", "space.bilibili.com/1383971575", "https://space.bilibili.com/1383971575", "FOYEGE · 哔哩哔哩"),
    ("YouTube", "@Fo_yege1664", "https://www.youtube.com/@Fo_yege1664", "FOYEGE · YouTube"),
    ("X", "x.com/Foyege24", "https://x.com/Foyege24", "FOYEGE · X"),
]

# html::after 静态兜底角标文案（每站点一行 + 版本号）
CREDIT_CSS_CONTENT = "FOYEGE · 作者主页\\A B站 space.bilibili.com/1383971575\\A YouTube @Fo_yege1664\\A X x.com/Foyege24\\A GitHub github.com/EvilJoker/patronus-night\\A ♥ 喜欢就点个 Star\\A v0.1.1"

# 调色板（供皮肤生成脚本引用，避免与父库漂移）
PALETTE = {
    "night": "#0B131A",
    "ink": "#1A0F06",
    "glass": "rgba(8, 13, 18, 0.58)",
    "glassBlurPx": 10,
    "accent": {
        "apricot": "#F7BE82",
        "apricotHi": "#FFD3A3",
        "lantern": "#F0A868",
        "lanternHi": "#FFBC85",
        "moonlight": "#9FC3DE",
        "moonlightHi": "#B9D6EA"
    },
    "text": {
        "primary": "#F5EFE6",
        "secondary": "#D6DEE4",
        "tertiary": "#C2D0DA",
        "dim": "#9AAEBB"
    }
}

# 4 张壁纸 SHA256（漂移校验用；与父库 assets/wall-*.png 一致）
WALL_SHA256 = {
    "wall-1.png": "3f771d25dda79b316a87aa0cace1b8b07e6d5608ae9a1c65a824f3ac2056473a",
    "wall-2.png": "a9370cd941f86825e6617af22237ed95b7fb7629f122a61ddd612a0c474c40a4",
    "wall-3.png": "83198649ce0d8afdae239faf67192be37add97079fbcdea43d7e1105f14ac047",
    "wall-4.png": "7c6755f214ba6b9068402073fbce5c50e51fe7b7325a7cc8e3d9c6d12706dd41"
}
