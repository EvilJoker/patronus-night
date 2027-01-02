#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 WorkBuddy 官方浅色主题 CSS 生成「守护神·夜幕」皮肤 skin.v2.css。

用法：
  python3 patronus-night/tools/gen_skin.py
  python3 patronus-night/tools/gen_skin.py --out /tmp/out
  WB_BASE_THEME_CSS=/path/to/skin.v2.css python3 patronus-night/tools/gen_skin.py

默认底稿：~/.workbuddy/appearance-resources/theme-touwj6-1795775832000/skin.v2.css
（WorkBuddy 官方浅色主题「折枝」槽位；本机已下载的外观资源）
产物：<out>/skin.v2.css（默认 patronus-night/packages/workbuddy/）+ assets/custom/ 的壁纸与头像。
"""
import argparse
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design_generated import CREDIT_CSS_CONTENT, CREDIT_CSS_CONTENT_EN, VERSION  # 由父库 design/brand.json 同步生成

THEME_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUT = THEME_DIR / "packages" / "workbuddy"
DEFAULT_BASE_CSS = os.path.expanduser(
    "~/.workbuddy/appearance-resources/theme-touwj6-1795775832000/skin.v2.css"
)

_parser = argparse.ArgumentParser(description="生成「守护神·夜幕」WorkBuddy 皮肤 skin.v2.css")
_parser.add_argument("--base-css", default=os.environ.get("WB_BASE_THEME_CSS", DEFAULT_BASE_CSS),
                     help="官方浅色主题底稿 skin.v2.css 路径")
_parser.add_argument("--out", default=str(DEFAULT_OUT),
                     help="输出目录（默认 patronus-night/packages/workbuddy）")
_args = _parser.parse_args()

SRC_CSS = _args.base_css
OUT_DIR = _args.out
if not os.path.isfile(SRC_CSS):
    sys.exit(f"找不到底稿 CSS：{SRC_CSS}\n可用 --base-css 或环境变量 WB_BASE_THEME_CSS 指定。")
os.makedirs(os.path.join(OUT_DIR, "assets", "custom"), exist_ok=True)

HOME = '#0B131A'; INSET = '#0D1820'; CARD = '#101C26'; PANEL = '#12202B'; PANEL2 = '#162531'
TEXT = '#EAF2F8'; MUTED = '#B9CAD8'; DIM = '#8DA2B3'
MOON = '#9FC3DE'; MOON_HI = '#B9D6EA'; MOON_DEEP = '#7FA6C2'; MOON_DARK = '#5F86A2'
WARM = '#F0A868'; WARM_HI = '#FFBC85'; WARM_FG = '#1A0F06'
DANGER = '#FF6B61'; GOOD = '#7FC79A'

# light(折枝) -> dark(守护神) color map (hex rgb, lowercase)
MAP = {
 'ffffff':'0e1820','fff':'0e1820',
 'fbfaf7':'0b131a','fbfaf8':'0b131a','fdfbf8':'0b131a',
 'f9f8f7':'0c151d','f8f7f5':'0c151d','f9f7f4':'0c151d','faf8f5':'101c26',
 'f7f5f2':'0e1820','f5f3f0':'101c26','f6f5f3':'0e1820','f6f3ef':'0e1820',
 'f4f3f1':'0d1720','f2f0ed':'12202b','f2efeb':'12202b','f2eee7':'12202b',
 'f0eeeb':'12202b','f1f0ee':'12202b','efede8':'14232f','edebe8':'14232f','ece9e6':'14232f',
 'e7e4de':'172936','e6e3df':'172936','e4e1dc':'172936','e4e1dd':'172936','e4e1de':'172936',
 'd6d1ca':'274051','cfcac2':'274051',
 'ebeae6':'0e1820','ebe8e4':'1b2c3a','f3f1ef':'15222d','f3f1ee':'15222d','f4f2f0':'15222d',
 # text tones
 '55514b':'eaf2f8','61584b':'c7d6e2','4e4b45':'b6c8d6','5b5956':'a9bccb','594632':'eaf2f8','555149':'eaf2f8',
 # brand (brown/grey) -> moonlight
 '7b766f':'9fc3de','948878':'b9d6ea','655b4e':'7fa6c2','514a3f':'5f86a2',
 '8c8171':'8fb4cf','95856e':'8fb4cf','a79b8a':'a9c9e4','b59d7c':'b9d6ea',
 'be824e':'f0a868','9d6636':'c98a54','87562c':'b27a4b','6e4522':'8e5f3a',
 # accents / semantic
 'e6c029':'f0a868','c1ac90':'d9a97e','ff5a52':'ff6b61',
 # misc greys
 '403d39':'22323f','070606':'0a1117',
}

LIGHT_SURFACES = {'fbfaf7','fbfaf8','fdfbf8','f9f8f7','f8f7f5','f9f7f4','faf8f5','f7f5f2','f5f3f0','f6f5f3','f6f3ef','f4f3f1','f2f0ed','f2efeb','f2eee7','f0eeeb','f1f0ee','efede8','edebe8','ece9e6','e7e4de','e6e3df','e4e1dc','e4e1dd','e4e1de','d6d1ca','cfcac2','ebeae6','ebe8e4','f3f1ef','f3f1ee','f4f2f0','ffffff','fff'}
TEXT_ON_TOKENS = ('foreground','-fg','on-primary','selected-fg','on-inverse','on-brand','text-on','text-inverse','text-white','button-primary-foreground')

warnings = []
def map_hex_token(name, tok):
    """tok like ffffff or ffffffe6 or #ffffff"""
    raw = tok[1:] if tok.startswith('#') else tok
    low = raw.lower()
    # expand 3-digit like fff or 000
    if len(low) == 3:
        low = ''.join(c*2 for c in low)
    if len(low) == 4:
        low = ''.join(c*2 for c in low)
    if len(low) in (6, 8):
        rgb, alpha = low[:6], low[6:]
        if rgb in MAP:
            new = MAP[rgb]
            # white used as foreground on colored control -> dark ink
            if rgb in ('ffffff','fff') and any(k in name for k in TEXT_ON_TOKENS):
                new = '0b1620'
            return new + alpha
        if rgb in ('000000','000'):
            return low
        # light surface-ish unknown -> map to panel
        r,g,b = int(rgb[0:2],16),int(rgb[2:4],16),int(rgb[4:6],16)
        lum = 0.299*r+0.587*g+0.114*b
        if lum > 200 and max(r,g,b)-min(r,g,b) < 30:
            warnings.append((name, low, 'unmapped-light->'+PANEL[1:].lower()))
            return PANEL[1:].lower() + alpha
        warnings.append((name, low, 'kept'))
        return low
    return low

HEX_RE = re.compile(r'#([0-9a-fA-F]{3,8})\b')
def transform_value(name, val):
    val = val.strip()
    if val.endswith('!important'):
        val = val[:-len('!important')].strip()
    if 'shadow' in name:
        return '0 16px 40px -8px rgba(0,0,0,.55), 0 2px 8px -2px rgba(0,0,0,.35)'
    def repl(m):
        return '#' + map_hex_token(name, m.group(1))
    return HEX_RE.sub(repl, val)

def get_decl_block(css):
    start = css.find('{') + 1
    # naive: first rule block has no nested braces
    end = css.find('}', start)
    block = css[start:end]
    decls = []
    for d in block.split(';'):
        d = d.strip()
        m = re.match(r'(--[\w-]+)\s*:\s*([\s\S]+?)\s*!important\s*$', d)
        if m:
            decls.append((m.group(1), m.group(2)))
    return decls

src = open(SRC_CSS, encoding='utf-8').read()
official = get_decl_block(src)
print('official decls:', len(official))

lines = []
lines.append('/* =========================================================================')
lines.append('   WorkBuddy 皮肤：守护神·夜幕 (Patronus Night)  ·  theme id: patronus-night')
lines.append('   灵感：12月27日.png  ·  底色 #0B131A / 月光 #9FC3DE / 灯笼暖光 #F0A868')
lines.append('   结构：1) 全量 token 暗色重映射  2) 核心变量覆盖  3) 组件层（壁纸/侧栏/输入区）')
lines.append('   ========================================================================= */')
lines.append('')

# ---------- 1. token remap ----------
lines.append('/* ---------- 1. Token remap: light -> 守护神夜幕 ---------- */')
lines.append(':root, body, .cr-theme, .cb-chat, body.light, body.dark, .light, .dark, .cb-light, .cb-dark,')
lines.append('html.cb-dark, html.cb-light, [data-theme="light"], [data-theme="dark"],')
lines.append('html[data-skin], .light .cbChat, .cb-light .cbChat, .cbChat.light, .cbChat.dark,')
lines.append('.light .cr-theme, .cr-theme[data-cr-theme=light], .cr-theme[data-cr-theme=dark],')
lines.append(':root.light, :root.dark, body[data-vscode-theme-name],')
lines.append('body[data-vscode-theme-name="IDE Light"], body[data-vscode-theme-name="IDE Night"] {')
seen = set()
for name, val in official:
    if name.startswith('--wb-skin-ui-'):
        continue
    newval = transform_value(name, val)
    lines.append(f'  {name}: {newval} !important;')
    seen.add(name)
lines.append('}')
lines.append('')

for n,c,w in warnings:
    pass

# ---------- 2. curated overrides ----------
lines.append('/* ---------- 2. Core palette ---------- */')
lines.append(':root, body, .cr-theme, .light .cr-theme, .cr-theme[data-cr-theme=light], body.light, body.dark, .light, .dark, .cb-light, .cb-dark, .light .cbChat, .cb-light .cbChat, .cbChat.light, .cbChat.dark, html.cb-dark, html.cb-light, html[data-skin], [data-theme="light"], [data-theme="dark"] {')
curated = {
 # skin ui scale
 '--wb-skin-ui-canvas': HOME,
 '--wb-skin-ui-secondary': '#0C151D',
 '--wb-skin-ui-hover': 'rgba(159, 195, 222, 0.08)',
 '--wb-skin-ui-selected': 'rgba(240, 168, 104, 0.15)',
 '--wb-skin-ui-menu-hover': '#14232F',
 '--wb-skin-ui-menu-selected': '#1B2E3F',
 '--wb-skin-ui-inset': INSET,
 '--wb-skin-ui-tag': '#152531',
 '--wb-skin-ui-border': 'rgba(159, 195, 222, 0.20)',
 '--wb-skin-ui-border-soft': 'rgba(159, 195, 222, 0.10)',
 '--wb-skin-ui-card': CARD,
 '--wb-skin-ui-text': TEXT,
 '--wb-skin-ui-accent': WARM,
 # surface tokens
 '--wb-bg-primary': HOME,
 '--wb-bg-secondary': '#0C151D',
 '--wb-bg-tertiary': CARD,
 '--wb-bg-content': HOME,
 '--wb-bg-card': CARD,
 '--wb-bg-card-strong': PANEL,
 '--wb-bg-elevated': PANEL2,
 '--wb-bg-hover': 'rgba(159, 195, 222, 0.08)',
 '--wb-bg-hover-light': 'rgba(159, 195, 222, 0.08)',
 '--wb-bg-item-selected': 'rgba(240, 168, 104, 0.15)',
 '--wb-bg-row-selected': 'rgba(240, 168, 104, 0.15)',
 '--wb-bg-active': 'rgba(240, 168, 104, 0.18)',
 '--wb-bg-input-inset': INSET,
 '--wb-bg-inset-strong': INSET,
 '--wb-home-bg-primary': HOME,
 '--wb-home-bg-secondary': HOME,
 '--wb-home-input-slot-bg': 'rgba(10, 17, 24, 0.62)',
 '--wb-home-composer-card-bg': 'rgba(10, 17, 24, 0.62)',
 '--wb-color-bg-primary-default': HOME,
 '--wb-color-bg-primary-hover': PANEL,
 '--wb-color-bg-primary-active': PANEL2,
 '--wb-color-bg-primary-hover-strong': PANEL2,
 '--wb-color-bg-secondary-default': '#0C151D',
 '--wb-color-bg-secondary-hover-active': '#101C26',
 '--wb-color-text-subtle': '#A9BCCB',
 # text
 '--wb-color-text-primary': TEXT,
 '--wb-text-strong': TEXT,
 '--wb-text-medium': MUTED,
 '--wb-text-weak': DIM,
 '--wb-text-muted': '#7F95A8',
 '--wb-text-white': '#F4F9FD',
 '--wb-color-text-secondary': MUTED,
 '--wb-color-text-secondary-solid': MUTED,
 '--wb-color-text-tertiary': DIM,
 '--wb-color-text-placeholder': '#72889C',
 '--wb-color-text-disabled': 'rgba(234, 242, 248, 0.32)',
 '--wb-color-text-solid': TEXT,
 '--cb-text-primary': TEXT,
 '--cb-text-secondary': MUTED,
 '--cb-text-tertiary': '#8DA2B3',
 '--cb-text-quaternary': '#73899C',
 '--vscode-editor-foreground': TEXT,
 '--cr-text-primary': TEXT,
 '--cr-internal-text-primary': TEXT,
 '--cr-text-secondary': MUTED,
 '--cr-internal-text-secondary': MUTED,
 '--cr-text-tertiary': DIM,
 '--cr-internal-text-tertiary': DIM,
 '--wb-todo-menu-text-default': TEXT,
 '--wb-todo-menu-text-heading': '#9DB2C3',
 # borders
 '--wb-color-border-primary': '#1F3242',
 '--wb-color-border-secondary': '#22394A',
 '--wb-color-border-tertiary': '#1A2B39',
 '--wb-color-border-solid': '#2A4254',
 '--wb-color-border-focus': '#F0A868',
 '--wb-border-default': 'rgba(159, 195, 222, 0.16)',
 '--wb-border-weak': 'rgba(159, 195, 222, 0.10)',
 '--wb-border-subtle': 'rgba(159, 195, 222, 0.08)',
 '--wb-border-subtle-soft': 'rgba(159, 195, 222, 0.07)',
 '--wb-border-card': 'rgba(159, 195, 222, 0.14)',
 '--wb-border-card-static': 'transparent',
 '--wb-border-control': 'rgba(159, 195, 222, 0.24)',
 '--wb-border-input': 'rgba(159, 195, 222, 0.18)',
 '--wb-border-selected': 'rgba(240, 168, 104, 0.45)',
 # brand / links -> moonlight
 '--wb-brand-primary': MOON,
 '--wb-brand-primary-subtle': 'rgba(159, 195, 222, 0.12)',
 '--wb-brand-primary-deep': '#6E9DBF',
 '--wb-brand-bright': MOON_HI,
 '--wb-brand-soft': 'rgba(159, 195, 222, 0.28)',
 '--wb-brand-accent': '#FFE3CB',
 '--wb-brand-accent-bg': '#2A2019',
 '--wb-brand-icon-bg': '#0E2A33',
 '--wb-color-text-brand-default': MOON,
 '--wb-color-text-brand-hover': MOON_HI,
 '--wb-color-text-brand-focus': '#D3E8F7',
 '--wb-color-text-brand-active': MOON_DEEP,
 '--wb-color-accent-brand': MOON,
 '--wb-color-text-link-default': MOON,
 '--wb-color-text-link-hover': MOON_HI,
 '--wb-text-link': MOON,
 '--wb-text-link-default': MOON,
 '--wb-text-link-brand': MOON,
 '--cb-text-link': MOON,
 '--vscode-textLink-foreground': MOON,
 '--wb-button-primary-bg': WARM,
 '--wb-button-primary-bg-hover': WARM_HI,
 '--wb-button-primary-bg-active': '#E09252',
 '--wb-button-primary-fg': WARM_FG,
 '--wb-button-primary-foreground': WARM_FG,
 '--cb-button-primary': WARM,
 '--cb-button-primary-foreground': WARM_FG,
 '--vscode-button-background': WARM,
 '--vscode-button-foreground': WARM_FG,
 '--wb-control-selected-bg': WARM,
 '--wb-control-selected-bg-hover': WARM_HI,
 '--wb-control-selected-fg': WARM_FG,
 '--wb-checkbox-color-bg-checked': WARM,
 '--wb-checkbox-color-border-checked': WARM,
 '--wb-brand-1': '#2A2019',
 '--wb-brand-3': '#6B4A2E',
 '--wb-brand-5': '#D08E55',
 '--wb-brand-7': WARM,
 '--wb-brand-8': WARM_HI,
 '--wb-brand-9': '#FFD3AE',
 '--wb-palette-brand-7': WARM,
 '--wb-palette-brand-8': WARM_HI,
 '--wb-palette-brand-9': '#FFD3AE',
 '--wb-palette-brand-5': '#D08E55',
 '--wb-palette-brand-blue': MOON,
 # accents
 '--wb-accent-blue': MOON,
 '--wb-accent-blue-soft': 'rgba(159, 195, 222, 0.14)',
 '--wb-accent-cyan': '#A9C9E4',
 '--wb-accent-cyan-soft': 'rgba(169, 201, 228, 0.12)',
 '--wb-accent-purple': '#8FB4CF',
 '--wb-accent-purple-light': '#B9D6EA',
 '--wb-accent-purple-soft': 'rgba(143, 180, 207, 0.14)',
 '--wb-accent-pink': MOON,
 '--wb-accent-teal': MOON,
 '--wb-accent-violet': '#8FB4CF',
 '--wb-accent-violet-soft': 'rgba(143, 180, 207, 0.12)',
 '--wb-accent-orange': WARM,
 '--wb-accent-orange-soft': 'rgba(240, 168, 104, 0.14)',
 '--wb-accent-unread': WARM,
 '--wb-accent-link-soft': 'rgba(159, 195, 222, 0.18)',
 '--wb-accent-link-soft-hover': 'rgba(159, 195, 222, 0.26)',
 '--wb-bg-focus-soft': 'rgba(240, 168, 104, 0.16)',
 '--wb-bg-action': WARM,
 '--wb-text-action': MOON,
 '--wb-border-action': MOON,
 # semantic
 '--wb-warning': WARM,
 '--wb-warning-soft': '#2A2019',
 '--wb-error': DANGER,
 '--wb-error-foreground': '#FF8A82',
 '--wb-color-text-error-default': '#FF7E75',
 '--wb-success': GOOD,
 '--wb-info': MOON,
 # palette primitives (never remap white/black themselves)
 '--wb-palette-white-10': '#ffffff1a',
 '--wb-palette-white-20': '#ffffff33',
 '--wb-palette-white-30': '#ffffff4d',
 '--wb-palette-white-40': '#ffffff66',
 '--wb-palette-white-50': '#ffffff80',
 '--wb-palette-white-60': '#ffffff99',
 '--wb-palette-white-70': '#ffffffb3',
 '--wb-palette-white-75': '#ffffffbf',
 '--wb-palette-white-80': '#ffffffcc',
 '--wb-palette-white-90': '#ffffffe6',
 '--wb-palette-white-100': '#ffffff',
 '--wb-palette-black-10': '#0000001a',
 '--wb-palette-black-20': '#00000033',
 '--wb-palette-black-30': '#0000004d',
 '--wb-palette-black-40': '#00000066',
 '--wb-palette-black-50': '#00000080',
 '--wb-palette-black-60': '#00000099',
 '--wb-palette-black-70': '#000000b3',
 '--wb-palette-black-75': '#000000bf',
 '--wb-palette-black-90': '#000000e6',
 '--wb-palette-black-100': '#000000',
 '--wb-text-on-primary': '#1A0F06',
 '--wb-text-inverse': '#0B131A',
 '--wb-text-on-inverse': '#0B131A',
 '--wb-text-white': '#F4F9FD',
 '--wb-button-primary-fg': '#1A0F06',
 '--wb-button-primary-fg-disabled': 'rgba(26, 15, 6, 0.5)',
 '--wb-button-loading-primary-fg': '#1A0F06',
 '--wb-control-selected-fg': '#1A0F06',
 '--wb-control-checkbox-selected-fg': '#1A0F06',
 '--wb-check-checkmark': '#1A0F06',
 '--wb-quick-action-selected-fg': '#1A0F06',
 '--wb-scene-tag-fg': '#FFE3CB',
 '--wb-mode-btn-active-fg': '#1A0F06',
 '--wb-mode-tag-fg': '#FFE3CB',
 '--wb-voice-input-btn-primary-fg': '#1A0F06',
 '--wb-badge-pending-bg': '#F0A868',
 '--wb-badge-pending-fg': '#1A0F06',
 '--wb-activity-card-action-fg': '#F4F9FD',
 # question-floating prompt (dialog uses --cb-question-floating-* defined in app base css)
 '--cb-question-floating-card-bg': '#0F1B25',
 '--cb-question-floating-header-bg': 'transparent',
 '--cb-question-floating-card-border': 'rgba(159, 195, 222, 0.20)',
 '--cb-question-floating-text-primary': TEXT,
 '--cb-question-floating-text-secondary': MUTED,
 '--cb-question-floating-text-muted': DIM,
 '--cb-question-floating-text-faint': 'rgba(141, 162, 179, 0.55)',
 '--cb-question-floating-text-strong': '#F4F9FD',
 '--cb-question-floating-divider': 'rgba(159, 195, 222, 0.12)',
 '--cb-question-floating-scrollbar-thumb': 'rgba(159, 195, 222, 0.24)',
 '--cb-question-floating-hover-bg': 'rgba(159, 195, 222, 0.10)',
 '--cb-question-floating-number-bg': PANEL2,
 '--cb-question-floating-number-active-bg': '#1E3444',
 '--cb-question-floating-skip-bg': 'rgba(159, 195, 222, 0.14)',
 '--cb-question-floating-skip-fg': TEXT,
 '--cb-question-floating-icon-active-bg': WARM,
 '--cb-question-floating-icon-active-fg': WARM_FG,
 '--cb-question-floating-icon-active-bg-hover': WARM_HI,
 '--cb-question-floating-icon-active-bg-active': '#E09252',
 '--cb-question-floating-checkbox-border': 'rgba(159, 195, 222, 0.45)',
 '--cb-question-floating-checkbox-bg': 'transparent',
 '--cb-question-floating-checkbox-checked-bg': WARM,
 '--cb-question-floating-checkbox-check-mark': WARM_FG,
 '--wb-badge-warning-bg': '#3A2A17',
 '--wb-bg-overlay-on-dark': '#ffffff0d',
 # main area / composer
 '--cb-main-area-background': 'rgba(9, 15, 22, 0.62)',
 '--wb-main-area-background': 'rgba(9, 15, 22, 0.62)',
 '--cb-main-area-border-color': 'rgba(159, 195, 222, 0.14)',
 '--wb-main-area-border-color': 'rgba(159, 195, 222, 0.14)',
 '--cb-main-area-box-shadow': '0 18px 44px rgba(0, 0, 0, 0.35)',
 '--wb-main-area-box-shadow': '0 18px 44px rgba(0, 0, 0, 0.35)',
 '--cb-sidebar-bg': 'rgba(8, 13, 18, 0.58)',
 '--wb-sidebar-bg': 'rgba(8, 13, 18, 0.58)',
 '--cb-panel-bg-primary': PANEL2,
 '--cb-dropdown-bg-color': PANEL2,
 '--wb-modal-panel-bg': PANEL2,
 '--cb-popover-bg': PANEL2,
 '--wb-popover-bg': PANEL2,
 # bubbles / code
 '--cb-user-bubble-bg': '#F7BE82',
 '--cb-user-bubble-color': '#1A0F06',
 '--cr-user-bubble-bg': '#F7BE82',
 '--cr-user-bubble-color': '#1A0F06',
 '--cb-markdown-table-border-color': 'rgba(159, 195, 222, 0.16)',
 '--cb-markdown-table-cell-bg': 'rgba(16, 28, 38, 0.55)',
 '--cb-markdown-table-header-bg': PANEL2,
 '--cb-markdown-code-block-bg': 'rgba(5, 10, 14, 0.72)',
 '--cb-markdown-code-block-border': 'rgba(159, 195, 222, 0.14)',
 '--cb-markdown-code-block-header-bg': 'rgba(159, 195, 222, 0.06)',
 '--cb-markdown-border-color': 'rgba(159, 195, 222, 0.12)',
 '--cr-bg-canvas': HOME,
 '--cr-bg-input-inset': INSET,
 '--cr-send-button-fill': WARM,
 '--cr-send-button-fill-stop': WARM_HI,
 '--cr-send-button-fill-disabled': 'rgba(159, 195, 222, 0.28)',
 '--cr-bg-primary-default': PANEL,
 '--cr-bg-elevated': PANEL2,
 '--cr-bg-hover': 'rgba(159, 195, 222, 0.08)',
 '--cr-item-hover-bg': 'rgba(159, 195, 222, 0.08)',
 '--cr-item-selected-bg': 'rgba(240, 168, 104, 0.15)',
 '--vscode-editor-background': INSET,
 '--vscode-input-background': INSET,
 '--vscode-input-border': 'rgba(159, 195, 222, 0.16)',
 '--vscode-widget-border': 'rgba(159, 195, 222, 0.14)',
 '--vscode-panel-border': 'rgba(159, 195, 222, 0.12)',
 '--cb-vscode-input-background': INSET,
 '--cb-content-background': HOME,
 '--cb-bg-primary': HOME,
 '--cb-bg-secondary': '#0C151D',
 '--cb-bg-tertiary': HOME,
 '--cb-stroke-secondary': 'rgba(159, 195, 222, 0.12)',
 '--cb-input-border-color': 'rgba(159, 195, 222, 0.18)',
 '--cb-popover-border': 'rgba(159, 195, 222, 0.14)',
 '--cb-shadow-popover': '0 24px 60px -12px rgba(0, 0, 0, 0.55), 0 4px 12px -4px rgba(0, 0, 0, 0.4)',
 # titlebar / window controls: light-theme default #333/#666 is unreadable on the dark menubar
 '--cb-vscode-titleBar-activeForeground': '#CFE0EE',
 '--cb-vscode-titleBar-inactiveForeground': '#8DA2B3',
 '--cb-vscode-titleBar-activeBackground': 'rgba(8, 13, 18, 0.58)',
 '--cb-vscode-titleBar-inactiveBackground': 'rgba(8, 13, 18, 0.58)',
 '--cb-titlebar-control-hover-background': 'rgba(159, 195, 222, 0.16)',
}
for k,v in curated.items():
    lines.append(f'  {k}: {v} !important;')
lines.append('}')
lines.append('')

# ---------- 2b. conversation-render (cr) internal tokens ----------
# 内置聊天区在 .cr-theme[data-cr-theme=light], .light .cr-theme 上定义了一套
# 独立的浅色变量（--cr-internal-*），特异性高于 :root，必须直接在 .cr-theme
# 上覆盖，否则消息正文仍是 #000000e6 黑字压在深色底上不可读。
lines.append('/* ---------- 2b. Conversation-render internal tokens (light -> patronus) ---------- */')
lines.append(':root, body, .cr-theme, .light .cr-theme, .cr-theme[data-cr-theme=light], .cr-theme[data-cr-theme=dark],')
lines.append('html[data-skin] .cr-theme, body[data-vscode-theme-name="IDE Light"] .cr-theme {')
cr_dark = {
 '--cr-internal-text-primary': TEXT,
 '--cr-internal-text-secondary': MUTED,
 '--cr-internal-text-tertiary': DIM,
 '--cr-internal-text-disabled': 'rgba(234, 242, 248, 0.32)',
 '--cr-internal-text-surplus': '#7F95A8',
 '--cr-internal-text-link': MOON,
 '--cr-internal-text-link-hover': MOON_HI,
 '--cr-internal-text-success': GOOD,
 '--cr-internal-text-error': DANGER,
 '--cr-internal-text-error-default': '#FF7E75',
 '--cr-internal-bg-canvas': HOME,
 '--cr-internal-bg-primary': '#0E1820',
 '--cr-internal-message-list-bottom-mask-bg': HOME,
 '--cr-internal-bg-primary-default': PANEL,
 '--cr-internal-bg-secondary': '#0C151D',
 '--cr-internal-bg-tertiary': CARD,
 '--cr-internal-bg-neutral-inset': INSET,
 '--cr-internal-bg-brand-inset': 'rgba(159, 195, 222, 0.14)',
 '--cr-internal-bg-elevated': PANEL2,
 '--cr-internal-bg-code': INSET,
 '--cr-internal-bg-code-header': PANEL,
 '--cr-internal-bg-hover': 'rgba(159, 195, 222, 0.08)',
 '--cr-internal-bg-emphasis-subtle': 'rgba(159, 195, 222, 0.14)',
 '--cr-internal-bg-contrast': TEXT,
 '--cr-internal-border-default': 'rgba(159, 195, 222, 0.16)',
 '--cr-internal-border-strong': 'rgba(159, 195, 222, 0.28)',
 '--cr-internal-border-primary': 'rgba(159, 195, 222, 0.20)',
 '--cr-internal-border-faint': 'rgba(159, 195, 222, 0.08)',
 '--cr-internal-icon-primary': '#C9D8E5',
 '--cr-internal-control-selected-bg': MOON,
 '--cr-internal-control-selected-fg': '#0B1620',
 '--cr-internal-icon-disabled': 'rgba(234, 242, 248, 0.30)',
 '--cr-internal-status-success': GOOD,
 '--cr-internal-status-error': DANGER,
 '--cr-internal-status-warning': WARM,
 '--cr-internal-status-info': '#7FB6D9',
 '--cr-internal-error-color': '#FF8A82',
 '--cr-internal-user-bubble-bg': 'rgba(240, 168, 104, 0.16)',
 '--cr-internal-im-outgoing-bubble-bg': 'rgba(240, 168, 104, 0.16)',
 '--cr-internal-scrollbar-thumb': 'rgba(159, 195, 222, 0.22)',
 '--cr-internal-scrollbar-thumb-hover': 'rgba(159, 195, 222, 0.38)',
 '--cr-internal-brand-primary': WARM,
 '--cr-internal-im-pill-button-text': WARM,
 '--cr-internal-send-button-fill': WARM,
 '--cr-internal-send-button-fill-stop': WARM_HI,
 '--cr-internal-send-button-fill-disabled': 'rgba(159, 195, 222, 0.28)',
 '--cr-internal-input-shell-border-from': 'rgba(159, 195, 222, 0.22)',
 '--cr-internal-input-shell-border-to': 'rgba(159, 195, 222, 0.10)',
 '--cr-internal-text-placeholder-from': 'rgba(159, 195, 222, 0.32)',
 '--cr-internal-text-placeholder-to': 'rgba(159, 195, 222, 0.46)',
 '--cr-internal-bg-input-inset': INSET,
 '--cr-internal-border-elevated': 'rgba(159, 195, 222, 0.22)',
 '--cr-internal-toggle-off-bg': '#22394A',
 '--cr-internal-badge-bg': 'rgba(159, 195, 222, 0.12)',
 '--cr-internal-badge-text': MUTED,
 '--cr-internal-popover-bg': PANEL2,
 '--cr-internal-popover-border': 'rgba(159, 195, 222, 0.22)',
 '--cr-internal-popover-divider': 'rgba(159, 195, 222, 0.12)',
 '--cr-internal-shadow-popover': '0 8px 28px rgba(0, 0, 0, 0.55), 0 2px 8px rgba(0, 0, 0, 0.40)',
 '--cr-internal-shadow-flyout': '0 8px 28px rgba(0, 0, 0, 0.55), 0 2px 8px rgba(0, 0, 0, 0.40)',
 '--cr-internal-tooltip-bg': '#1B2E3F',
 '--cr-internal-tooltip-text-color': TEXT,
 '--cr-internal-item-hover-bg': 'rgba(159, 195, 222, 0.08)',
 '--cr-internal-item-self-hover-bg': 'rgba(159, 195, 222, 0.05)',
 '--cr-internal-item-selected-bg': 'rgba(240, 168, 104, 0.15)',
 '--cr-internal-badge-enterprise-fg': WARM,
 '--cr-internal-avatar-fallback-bg': '#1B2E3F',
 '--cr-internal-avatar-fallback-fg': MUTED,
 '--cr-internal-chip-hover-bg': 'rgba(159, 195, 222, 0.10)',
 '--cr-internal-permission-danger': '#FF8A82',
 '--cr-internal-accent': MOON,
 '--cr-internal-accent-secondary': '#C7B3F0',
 '--cr-internal-focus-border': WARM,
 '--cr-internal-symbol-color': MOON,
 '--cr-internal-symbol-background': PANEL,
 '--cr-internal-symbol-hover-background': 'rgba(159, 195, 222, 0.16)',
 '--cr-internal-bg-code-inline': 'rgba(159, 195, 222, 0.12)',
 '--cr-internal-tag-bg': 'rgba(159, 195, 222, 0.12)',
 '--cr-internal-tag-selected-bg': 'rgba(240, 168, 104, 0.20)',
 '--cr-internal-tag-selected-text': '#FFE3CB',
 '--cr-internal-tag-skill-bg': PANEL,
 '--cr-internal-tag-skill-bg-hover': PANEL2,
 '--cr-internal-tag-skill-bg-active': PANEL2,
 '--cr-internal-tag-message-quote-bg': 'rgba(159, 195, 222, 0.10)',
 '--cr-internal-tag-message-quote-bg-hover': 'rgba(159, 195, 222, 0.16)',
 '--cr-internal-tag-message-quote-bg-active': 'rgba(159, 195, 222, 0.16)',
 '--cr-internal-tag-error-bg': 'rgba(255, 107, 97, 0.20)',
 '--cr-internal-tag-error-fg': '#FF8A82',
 '--cr-internal-bg-input-slot-gradient': 'linear-gradient(180deg, #0D1820 0%, #0B131A 100%)',
 '--cr-internal-notification-warning-bg': 'rgba(240, 168, 104, 0.12)',
 '--cr-internal-notification-warning-border': 'rgba(240, 168, 104, 0.40)',
 '--cr-internal-notification-error-bg': 'rgba(255, 107, 97, 0.12)',
 '--cr-internal-notification-error-border': 'rgba(255, 107, 97, 0.40)',
 '--cr-internal-notification-info-bg': 'rgba(159, 195, 222, 0.12)',
 '--cr-internal-notification-info-border': 'rgba(159, 195, 222, 0.40)',
 '--cr-internal-notification-success-bg': 'rgba(127, 199, 154, 0.12)',
 '--cr-internal-notification-success-border': 'rgba(127, 199, 154, 0.40)',
 '--cr-internal-scene-tag-bg': 'rgba(240, 168, 104, 0.18)',
 '--cr-internal-scene-tag-fg': '#FFE3CB',
 '--cr-internal-scene-tag-bg-hover': 'rgba(240, 168, 104, 0.26)',
 '--cr-internal-scene-tag-bg-active': 'rgba(240, 168, 104, 0.26)',
 '--cr-internal-overlay-scrim': 'rgba(0, 0, 0, 0.62)',
 '--cr-internal-color-on-accent': '#0B1620',
 '--cr-internal-danger-bg': DANGER,
 '--cr-internal-danger-bg-hover': '#FF7F76',
 '--cr-internal-danger-bg-disabled': 'rgba(255, 107, 97, 0.35)',
 '--cr-internal-danger-action-bg': '#E0574F',
 '--cr-internal-danger-action-bg-hover': '#EC6A62',
 '--cr-internal-drop-zone-overlay-bg': 'rgba(0, 0, 0, 0.62)',
 '--cr-internal-drop-zone-panel-bg': PANEL2,
 '--cr-internal-drop-zone-panel-fg': TEXT,
 '--cr-internal-drop-zone-kbd-bg': PANEL,
 '--cr-internal-drop-zone-kbd-border': '#22394A',
 '--cr-internal-shadow-floating-control': '0 0 24px rgba(0, 0, 0, 0.45)',
 '--cr-internal-shadow-panel-light': '0 4px 16px rgba(0, 0, 0, 0.50), 0 1px 4px rgba(0, 0, 0, 0.40)',
 '--cr-internal-shadow-dialog': '0 12px 40px rgba(0, 0, 0, 0.65)',
 '--cr-internal-shadow-modal': '0 12px 56px rgba(0, 0, 0, 0.65), 0 6px 16px rgba(0, 0, 0, 0.50)',
 '--cr-internal-shadow-switch-thumb': '0 1px 2px rgba(0, 0, 0, 0.60)',
 '--cr-internal-shadow-input-container': '0 16px 32px -8px rgba(0, 0, 0, 0.45), 0 2px 4px -4px rgba(0, 0, 0, 0.40)',
 '--cr-internal-shadow-input-container-focused': '0 16px 32px -8px rgba(0, 0, 0, 0.55), 0 2px 4px -4px rgba(0, 0, 0, 0.50)',
 '--cr-internal-bg-active': 'rgba(159, 195, 222, 0.14)',
 '--cr-code-fg': '#EAF2F8',
 '--cr-code-comment': '#7C8FA3',
 '--cr-code-keyword': '#F08D7A',
 '--cr-code-entity': '#C7A8F0',
 '--cr-code-constant': '#9FC3DE',
 '--cr-code-string': '#A8D49A',
 '--cr-code-builtin': '#F0A868',
 '--cr-code-tag': '#7FC79A',
}
for k, v in cr_dark.items():
    lines.append(f'  {k}: {v} !important;')
lines.append('}')
lines.append('')

# ---------- 3. components ----------
comp = r'''
/* ---------- 3. Components: wallpaper / glass / warm focus ---------- */

/* base canvas behind everything */
html, body {
  background-color: #070C10 !important;
  color: #EAF2F8 !important;
}

/* full-window wallpaper carousel — 4 images, 60s each, 2s cross-fade (pure CSS) */
@property --wb-wall-b {
  syntax: "<image>";
  inherits: false;
  initial-value: url("./assets/custom/wall-1.png");
}
@property --wb-wall-a {
  syntax: "<image>";
  inherits: false;
  initial-value: url("./assets/custom/wall-2.png");
}
.teams-container,
.teams-container.is-mac {
  position: relative !important;
  z-index: 0 !important;
  background-color: #0B131A !important;
  background-image: url("./assets/custom/wall-1.png") !important;
  background-size: cover !important;
  background-position: 62% 40% !important;
  background-repeat: no-repeat !important;
}
/* two stacked layers behind the UI: ::before (bottom) holds even frames, ::after (top) fades odd frames in and out.
   ::before switches 1->3 at 118s and 3->1 at 238s while ::after is still opaque; ::after switches 2->4 at 178s while transparent. */
.teams-container::before,
.teams-container::after {
  content: "" !important;
  position: absolute !important;
  inset: 0 !important;
  z-index: -1 !important;
  pointer-events: none !important;
  background-size: cover !important;
  background-position: 62% 40% !important;
  background-repeat: no-repeat !important;
}
.teams-container::before {
  background-image: var(--wb-wall-b) !important;
  animation: wb-wall-b-swap 240s linear infinite !important;
}
.teams-container::after {
  opacity: 0;
  background-image: var(--wb-wall-a) !important;
  animation: wb-wall-a-swap 240s linear infinite, wb-wall-a-fade 240s linear infinite !important;
}
@keyframes wb-wall-b-swap {
  0%, 49.14% { --wb-wall-b: url("./assets/custom/wall-1.png"); }
  49.2%, 99.14% { --wb-wall-b: url("./assets/custom/wall-3.png"); }
  99.2%, 100% { --wb-wall-b: url("./assets/custom/wall-1.png"); }
}
@keyframes wb-wall-a-swap {
  0%, 74.14% { --wb-wall-a: url("./assets/custom/wall-2.png"); }
  74.2%, 100% { --wb-wall-a: url("./assets/custom/wall-4.png"); }
}
@keyframes wb-wall-a-fade {
  0% { opacity: 0; }
  24.1667% { opacity: 0; }
  25% { opacity: 1; }
  49.1667% { opacity: 1; }
  50% { opacity: 0; }
  74.1667% { opacity: 0; }
  75% { opacity: 1; }
  99.1667% { opacity: 1; }
  100% { opacity: 0; }
}
.wb-home-route,
.teams-content-wrapper .teams-main-content .main-content--welcome {
  background-color: transparent !important;
  background-image: none !important;
}
.wb-home-route > video,
.wb-home-route video {
  display: none !important;
}

/* main window wrappers must stay transparent so the wallpaper shows through */
.teams-container .teams-grid-scroll-content,
.teams-container .layout-window-frame,
.teams-container .layout-window-frame__body,
.teams-container .layout-window-frame__row,
.teams-container .layout-window-frame__content,
.teams-container .layout-window-frame__main,
.teams-container .layout-window-frame__outlet,
.teams-container .conversation-page-chrome,
.teams-container .conversation-page-chrome__content,
.teams-container .conversation-page-chrome__shell,
.teams-container .conversation-shell {
  background-color: transparent !important;
  background-image: none !important;
}

/* conversation pages stay dark glass */
.teams-main-content .main-content--chat,
.teams-main-content .main-content--welcome,
[class*="hasMaxContentWidth"] {
  background-color: transparent !important;
}
.main-content--chat .workbuddy-topbar--mac,
.teams-main-content .main-content--chat .workbuddy-topbar--mac {
  background: rgba(8, 14, 20, 0.45) !important;
  backdrop-filter: blur(14px) !important;
  -webkit-backdrop-filter: blur(14px) !important;
}
.wb-home-route > .workbuddy-topbar,
.wb-home-route .wb-home-cloud-header {
  background: rgba(8, 14, 20, 0.38) !important;
  border-bottom-color: rgba(159, 195, 222, 0.10) !important;
}

/* sidebar glass */
.conversation-list,
.cb-sidebar-nav,
.conversation-list-topbar,
.conversation-list-header,
.conversation-list-content,
.conversation-list-footer {
  background: rgba(8, 13, 18, 0.58) !important;
  --cb-sidebar-bg: rgba(8, 13, 18, 0.58) !important;
  backdrop-filter: blur(20px) saturate(125%) !important;
  -webkit-backdrop-filter: blur(20px) saturate(125%) !important;
}
.conversation-list {
  border-right: 1px solid rgba(159, 195, 222, 0.12) !important;
}
.claw-sidebar-drawer,
.claw-sidebar-drawer--pinned {
  background: rgba(9, 15, 21, 0.86) !important;
  --cb-sidebar-bg: rgba(9, 15, 21, 0.86) !important;
  backdrop-filter: blur(22px) saturate(120%) !important;
  -webkit-backdrop-filter: blur(22px) saturate(120%) !important;
  border-right: 1px solid rgba(159, 195, 222, 0.10) !important;
}
.conversation-section-label,
.collapsible-section-header,
.collapsible-section > [class*="_header_"] {
  background: transparent !important;
  color: #7F95A8 !important;
}
.conversation-section-label:hover,
.collapsible-section-header:hover,
.collapsible-section > [class*="_header_"]:hover {
  background: rgba(159, 195, 222, 0.06) !important;
}
.conversation-list-content .conversation-agent-card:hover,
.claw-sidebar-drawer .conversation-agent-card:hover {
  background: rgba(159, 195, 222, 0.08) !important;
}
.conversation-list-content .conversation-agent-card[class*="selected"],
.claw-sidebar-drawer .conversation-agent-card[class*="selected"] {
  background: rgba(240, 168, 104, 0.15) !important;
  box-shadow: inset 2px 0 0 #F0A868 !important;
  color: #FFE3CB !important;
  border-radius: 8px !important;
}
.conversation-list-content .conversation-agent-card[class*="selected"]:hover,
.claw-sidebar-drawer .conversation-agent-card[class*="selected"]:hover {
  background: rgba(240, 168, 104, 0.20) !important;
}

/* home cards & quick actions -> glass chips */
.wb-home-composer .quick-actions__item {
  background: rgba(159, 195, 222, 0.10) !important;
  color: #CFE0EE !important;
  border: 1px solid rgba(159, 195, 222, 0.14) !important;
}
.wb-home-composer .quick-actions__item:hover {
  background: rgba(159, 195, 222, 0.16) !important;
}
.wb-home-composer .quick-actions__item.quick-actions__item--selected {
  background: #F0A868 !important;
  color: #1A0F06 !important;
  border-color: #F0A868 !important;
}
:root .wb-home-composer .quick-actions--fade-right::after,
:root .wb-home-composer .quick-actions--fade-left::before,
:root .wb-home-composer .quick-actions-sub-wrapper--fade-right::after,
:root .wb-home-composer .quick-actions-sub-wrapper--fade-left::before,
:root .quick-actions--fade-right::after,
:root .quick-actions--fade-left::before {
  background: transparent !important;
  background-image: none !important;
}
.wb-home-header__title {
  color: #F2F8FD !important;
  text-shadow: 0 2px 18px rgba(0, 0, 0, 0.55);
}
#root [class*="quick-actions"], #root .wb-skill-rec-bar__chips-wrap {
  background: transparent !important;
}

/* composer glass */
.wb-home-composer__input-slot,
.wb-home-composer__input-slot [class*="mainArea"] {
  --cb-main-area-background: rgba(10, 17, 24, 0.62) !important;
  --wb-main-area-background: rgba(10, 17, 24, 0.62) !important;
  background: rgba(10, 17, 24, 0.62) !important;
  backdrop-filter: blur(22px) saturate(120%) !important;
  -webkit-backdrop-filter: blur(22px) saturate(120%) !important;
  border: 1px solid rgba(159, 195, 222, 0.22) !important;
  border-radius: 16px !important;
  box-shadow: 0 18px 44px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
}
.wb-home-composer__input-slot {
  --cb-scene-tag-bg: rgba(240, 168, 104, 0.18) !important;
  --cb-scene-tag-fg: #FFE3CB !important;
}

/* user message bubble: bright apricot orange with deep-brown text for contrast */
.cr-self-bubble {
  color: #1A0F06 !important;
}
.cr-self-bubble p,
.cr-self-bubble span,
.cr-self-bubble .cr-user-content,
.cr-self-bubble .cr-user-content * {
  color: #1A0F06 !important;
}
/* attachment chips inside the orange bubble: dark pill + light text (do not inherit the bubble's dark text color) */
.cr-self-bubble .cr-user-content [data-chip-tooltip],
.cr-self-bubble .cr-user-content [data-chip-tooltip] span,
.cr-self-bubble .cr-user-content [data-content-block-type],
.cr-self-bubble .cr-user-content [data-content-block-type] span {
  color: #E6F1FA !important;
}
/* message edit box: solid panel matching the bubble so text stays crisp over the wallpaper */
.user-message-editor,
.cr-user-message-editor {
  background-color: #F7BE82 !important;
  color: #1A0F06 !important;
}
.user-message-editor [contenteditable],
.user-message-editor p,
.user-message-editor span,
.cr-user-message-editor [contenteditable],
.cr-user-message-editor p,
.cr-user-message-editor span {
  color: #1A0F06 !important;
}
.user-message-editor .cr-user-message-editor__hint,
.user-message-editor .cr-user-message-editor__hint-icon,
.cr-user-message-editor .cr-user-message-editor__hint,
.cr-user-message-editor .cr-user-message-editor__hint-icon {
  color: #4A3420 !important;
}

/* send buttons: the real composer uses .cr-send-button — let its self-filling circle
   SVG be colored by tokens (--cr-send-button-fill / -stop / -disabled); do NOT paint
   a gradient background or override color here, otherwise the round icon turns into
   an orange square.  (Earlier selectors [class*="send"][class*="button"] matched
   .cr-send-button and caused the square artifact.) */
:root .wb-home-composer .wb-button--inverse:hover,
:root .wb-home-composer .wb-button--login:hover,
:root .colleague-chat-page .wb-button--inverse:hover,
:root .colleague-chat-page .wb-button--login:hover,
:root [class*="chatInput"] .wb-button--inverse:hover,
:root [class*="chatInput"] .wb-button--login:hover,
:root [class*="inputArea"] .wb-button--inverse:hover,
:root [class*="inputArea"] .wb-button--login:hover {
  background: #FFBC85 !important;
  background-color: #FFBC85 !important;
  color: #1A0F06 !important;
}

/* inline code & markdown blocks */
:root [class*="cbChat"] code:not([class]),
:root [class*="cbChat"] p>code,
:root [class*="cbChat"] li>code,
:root [class*="cbChat"] td>code,
:root [class*="message"] code:not([class]),
:root [class*="message"] p>code,
:root [class*="message"] li>code {
  background: rgba(159, 195, 222, 0.12) !important;
  color: #DCEBF7 !important;
  border: 1px solid rgba(159, 195, 222, 0.12) !important;
}
:root [class*="fileTag"],
:root [class*="skillTag"] {
  background: #152531 !important;
  color: #C7D9E8 !important;
}

/* popovers / dropdowns / modals */
:root [class*="notifications-panel"],
:root .automation-main-page .code-buddy-automation .atm-toolbar,
:root .automation-main-page .code-buddy-automation .automation-workspace__content,
:root .expert-center-light .ec-page-layout .ec-main-content {
  background: #0E1820 !important;
}
:root [class*="modelItem"]:hover:not([class*="disabled"]) {
  background: #152531 !important;
}
:root [class*="contentOverlayWrapper"] [class*="topRightSlotStandalone"] img {
  --wb-custom-img-img: url("./assets/custom/patronus-avatar.jpg") !important;
  content: var(--wb-custom-img-img) !important;
}

/* scrollbars */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb {
  background: rgba(159, 195, 222, 0.22);
  border-radius: 8px;
  border: 3px solid transparent;
  background-clip: content-box;
}
::-webkit-scrollbar-thumb:hover { background: rgba(159, 195, 222, 0.36); background-clip: content-box; }

/* shadow-dom growth slots in the account menu: their default light-theme icons
   (Buddy加油站 / 去邀约) are painted rgba(0,0,0,.7) and vanish on dark surfaces */
.wb-slot--menu-signin {
  --fuel-menu-icon-color: #EAF2F8 !important;
  --fuel-menu-hover-bg: rgba(159, 195, 222, 0.10) !important;
  --fuel-menu-arrow-color: #9FC3DE !important;
}
.wb-slot--menu-growth-content {
  --menu-icon-color: #EAF2F8 !important;
  --menu-arrow-color: #9FC3DE !important;
}

/* assistant turn: soft dark backing behind header/status/body/footer so all text stays readable over bright wallpapers */
.cr-agent {
  background-color: rgba(8, 13, 18, 0.5) !important;
  border-radius: 18px !important;
  padding: 12px 16px !important;
  margin: -12px -16px !important;
}

/* hide conversation hydration skeleton bars: they show through the transparent
   bright wallpaper as glaring strips while switching sessions */
.cr-message-list__hydration-skeleton .react-loading-skeleton {
  display: none !important;
}

/* titlebar / window controls: keep the Linux menubar text and minimize/maximize/close
   glyphs legible on the dark titlebar (light theme defaults #333/#666 vanish here) */
#workbuddy-menubar-container,
.workbuddy-window-controls,
.workbuddy-window-control-button {
  color: #CFE0EE !important;
}
.workbuddy-window-controls.inactive,
#workbuddy-menubar-container.inactive {
  color: #8DA2B3 !important;
}
.workbuddy-window-control-button:hover {
  background: rgba(159, 195, 222, 0.16) !important;
}
.workbuddy-window-control-button.close:hover {
  background: #FF6B61 !important;
  color: #FFFFFF !important;
}

/* selection */
::selection { background: rgba(240, 168, 104, 0.35); color: #FFF4E8; }

/* author credit badge in the bottom-right of the wallpaper (never baked into PNG).
   Each homepage occupies its own line, followed by the GitHub row and a heart pill
   that asks for a GitHub Star, plus skin version v0.2.0. Skins are CSS-only,
   so html::after is the static fallback (one line per site, quiet text reminder,
   no pointer events); when tools/apply_credit.py injects the real clickable DOM
   #wb-foyege-credit, :has() hides the fallback so every line becomes a one-click
   link, the heart pill jumps to the repo, and the "Check for updates" button
   becomes available. */
html::after {
  content: "FOYEGE · 作者主页\A B站 space.bilibili.com/1383971575\A YouTube @Fo_yege1664\A X x.com/Foyege24\A GitHub github.com/EvilJoker/patronus-night\A ♥ 喜欢就点个 Star\A v0.2.0";
  position: fixed !important;
  right: 24px !important;
  bottom: 68px !important;
  z-index: 0 !important;
  padding: 8px 12px;
  border-radius: 12px;
  background: rgba(8, 13, 18, 0.34);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.22);
  color: rgba(245, 239, 230, 0.90);
  font: 400 11px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  letter-spacing: 0.02em;
  text-align: right;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.55);
  white-space: pre;
  opacity: 0.62;
  pointer-events: none !important;
}
/* English fallback text: shown only when the document declares lang="en" and
   the clickable badge is absent (browser language is detected by the script). */
html:lang(en):not(:has(#wb-foyege-credit))::after {
  content: "FOYEGE · Author Links\A Bilibili space.bilibili.com/1383971575\A YouTube @Fo_yege1664\A X x.com/Foyege24\A GitHub github.com/EvilJoker/patronus-night\A ♥ Love it? Star it\A v0.2.0";
}
html:has(#wb-foyege-credit)::after { content: none !important; }

/* clickable DOM credit (injected by tools/inject_credit.py): one line per site,
   every line is an <a> that jumps straight to FOYEGE's official homepage. */
#wb-foyege-credit {
  position: fixed !important;
  right: 24px !important;
  bottom: 68px !important;
  z-index: 0 !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: flex-end;
  gap: 2px;
  padding: 8px 12px;
  border-radius: 12px;
  background: rgba(8, 13, 18, 0.34);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.22);
  color: rgba(245, 239, 230, 0.90);
  font: 400 11px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  letter-spacing: 0.02em;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.55);
  opacity: 0.62;
  transition: opacity 180ms ease, background 180ms ease;
  user-select: none;
}
#wb-foyege-credit .wb-credit-title {
  font-size: 9px;
  letter-spacing: 0.12em;
  opacity: 0.72;
  margin-bottom: 2px;
}
#wb-foyege-credit a.wb-credit-row {
  display: flex !important;
  align-items: baseline;
  gap: 8px;
  padding: 1px 0;
  color: inherit !important;
  text-decoration: none !important;
  border-bottom: 1px solid transparent;
}
#wb-foyege-credit .wb-credit-site { min-width: 46px; text-align: right; font-weight: 600; }
#wb-foyege-credit .wb-credit-url { font-size: 10px; opacity: 0.72; }
/* "love it -> star it" pill: a warm heart that jumps to the GitHub repo. The
   only goal of this CTA is a GitHub Star from people who actually like the skin. */
#wb-foyege-credit a.wb-credit-star {
  display: inline-flex !important;
  align-items: center;
  align-self: flex-end;
  gap: 5px;
  margin-top: 6px;
  padding: 2px 9px 2px 8px;
  border: 1px solid rgba(255, 150, 162, 0.42);
  border-radius: 999px;
  background: rgba(255, 140, 156, 0.10);
  color: #FFD9DC !important;
  font-size: 9.5px;
  line-height: 1.5;
  text-decoration: none !important;
  transition: background 180ms ease, border-color 180ms ease, color 180ms ease;
}
#wb-foyege-credit .wb-credit-heart {
  display: inline-block;
  color: #FF8FA0;
  font-size: 11px;
  line-height: 1;
  text-shadow: 0 0 6px rgba(255, 143, 160, 0.45);
  transform-origin: center;
  animation: wb-credit-heartbeat 2.6s ease-in-out infinite;
}
@keyframes wb-credit-heartbeat {
  0%, 62%, 100% { transform: scale(1); }
  70% { transform: scale(1.22); }
  80% { transform: scale(0.98); }
  90% { transform: scale(1.14); }
}
#wb-foyege-credit a.wb-credit-star:hover,
#wb-foyege-credit a.wb-credit-star:focus-visible {
  background: rgba(255, 140, 156, 0.22);
  border-color: #FFB3BC;
  color: #FFE7E9 !important;
}
#wb-foyege-credit a.wb-credit-star:hover .wb-credit-heart,
#wb-foyege-credit a.wb-credit-star:focus-visible .wb-credit-heart { color: #FFB3BC; }
#wb-foyege-credit .wb-credit-foot {
  display: flex !important;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 5px;
  padding-top: 5px;
  border-top: 1px solid rgba(245, 239, 230, 0.14);
  font-size: 9px;
}
#wb-foyege-credit .wb-credit-ver { letter-spacing: 0.06em; opacity: 0.7; }
#wb-foyege-credit .wb-credit-langs { display: inline-flex !important; align-items: center; gap: 4px; }
#wb-foyege-credit .wb-credit-lang-btn {
  appearance: none;
  border: 1px solid rgba(247, 190, 130, 0.4);
  border-radius: 999px;
  background: rgba(247, 190, 130, 0.08);
  color: #FFD3A3;
  font: 400 9px/1.4 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  letter-spacing: 0.02em;
  padding: 1px 6px;
  cursor: pointer;
  opacity: 0.7;
  transition: background 180ms ease, border-color 180ms ease, color 180ms ease;
}
#wb-foyege-credit .wb-credit-lang-btn:hover,
#wb-foyege-credit .wb-credit-lang-btn:focus-visible {
  background: rgba(247, 190, 130, 0.22);
  border-color: #FFD3A3;
}
#wb-foyege-credit .wb-credit-lang-btn[aria-pressed="true"] {
  background: rgba(247, 190, 130, 0.24);
  border-color: #FFD3A3;
  opacity: 1;
  font-weight: 600;
}
#wb-foyege-credit .wb-credit-check {
  appearance: none;
  border: 1px solid rgba(247, 190, 130, 0.4);
  border-radius: 999px;
  background: rgba(247, 190, 130, 0.08);
  color: #FFD3A3;
  font: 400 9px/1.4 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  letter-spacing: 0.02em;
  padding: 2px 8px;
  cursor: pointer;
  transition: background 180ms ease, border-color 180ms ease;
}
#wb-foyege-credit .wb-credit-check:hover,
#wb-foyege-credit .wb-credit-check:focus-visible {
  background: rgba(247, 190, 130, 0.22);
  border-color: #FFD3A3;
}
#wb-foyege-credit .wb-credit-check:disabled { opacity: 0.6; cursor: default; }
#wb-foyege-credit .wb-credit-status {
  max-width: 220px;
  margin-top: 4px;
  font-size: 9px;
  line-height: 1.5;
  color: #FFD3A3;
  text-align: right;
  white-space: normal;
}
#wb-foyege-credit .wb-credit-status a {
  color: #FFD3A3 !important;
  text-decoration: underline;
  border-bottom: none !important;
}
#wb-foyege-credit:hover,
#wb-foyege-credit:focus-within { opacity: 1; background: rgba(8, 13, 18, 0.64); }
#wb-foyege-credit a.wb-credit-row:hover,
#wb-foyege-credit a.wb-credit-row:focus-visible {
  color: #FFD3A3 !important;
  border-bottom-color: rgba(247, 190, 130, 0.55);
}
@media (prefers-reduced-motion: reduce) {
  #wb-foyege-credit { transition: none !important; }
  #wb-foyege-credit .wb-credit-heart { animation: none !important; }
}
'''
# 角标静态兜底文案与版本号来自真源（design_generated.py）
old_credit = 'content: "FOYEGE · 作者主页\\A B站 space.bilibili.com/1383971575\\A YouTube @Fo_yege1664\\A X x.com/Foyege24\\A GitHub github.com/EvilJoker/patronus-night\\A ♥ 喜欢就点个 Star\\A v0.2.0";'
assert old_credit in comp, 'comp 中的角标 content 锚点未命中'
# CREDIT_CSS_CONTENT 内含 CSS 的 \A 换行转义，直接嵌入字符串，不能经 json.dumps 二次转义
safe_credit = CREDIT_CSS_CONTENT.replace('"', '\\"')
comp = comp.replace(old_credit, f'content: "{safe_credit}";', 1)
# 英文静态兜底文案（html:lang(en) 变体）
old_credit_en = 'content: "FOYEGE · Author Links\\A Bilibili space.bilibili.com/1383971575\\A YouTube @Fo_yege1664\\A X x.com/Foyege24\\A GitHub github.com/EvilJoker/patronus-night\\A ♥ Love it? Star it\\A v0.2.0";'
assert old_credit_en in comp, 'comp 中的英文角标 content 锚点未命中'
safe_credit_en = CREDIT_CSS_CONTENT_EN.replace('"', '\\"')
comp = comp.replace(old_credit_en, f'content: "{safe_credit_en}";', 1)
comp = comp.replace('plus skin version v0.2.0.', f'plus skin version v{VERSION}.', 1)
lines.append(comp)
css = '\n'.join(lines)

# verify braces balanced (ignore braces in comments/strings roughly)
opens = css.count('{'); closes = css.count('}')
print('braces', opens, closes)
open(os.path.join(OUT_DIR, 'skin.v2.css'), 'w', encoding='utf-8').write(css)
print('wrote css', len(css), 'bytes')

# asset copy
for _i in range(1, 5):
    shutil.copyfile(
        THEME_DIR / 'preview' / 'wallpapers' / f'wall-{_i}.png',
        os.path.join(OUT_DIR, 'assets', 'custom', f'wall-{_i}.png'),
    )
shutil.copyfile(THEME_DIR / 'preview' / 'patronus.jpg', os.path.join(OUT_DIR, 'assets', 'custom', 'patronus-avatar.jpg'))

# report unmapped colors
from collections import Counter
c = Counter((w[0],w[1],w[2]) for w in warnings)
print('warnings:', len(warnings))
kept = sorted(set(w[1] for w in warnings if w[2]=='kept'))
print('kept colors sample:', kept[:80])
lightmap = sorted(set(w[1] for w in warnings if w[2].startswith('unmapped')))
print('unmapped light count:', len(lightmap), lightmap[:40])
