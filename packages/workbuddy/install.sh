#!/bin/bash
# 守护神·夜幕 / WorkBuddy 皮肤安装脚本（槽位法）
#
# 原理：WorkBuddy 桌面端的外观主题只来自官方目录（远端 catalog），没有本地
# 导入入口；但客户端会优先读取
#   ~/.workbuddy/appearance-resources/<resourceKey>-<updatedAt>/skin.v2.css
# 的本地缓存。本脚本占用一个从未下载过的官方免费主题槽位（庄周捕蝶 /
# theme-tpnzvm），写入我们的 CSS 与资源；之后在「设置 → 外观」里点选
# 「庄周捕蝶」即应用本皮肤。
#
# 只新增目录，不改动任何已有主题、启动项或应用文件；随时可 uninstall.sh 还原。
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RES="$HOME/.workbuddy/appearance-resources"
SLOT="theme-tpnzvm-1798192025000"   # 庄周捕蝶（官方免费主题，未下载过）
DEST="$RES/$SLOT"
MARKER=".patronus-night"

if [ ! -f "$HERE/skin.v2.css" ]; then
  echo "缺少 skin.v2.css，请在 packages/workbuddy 目录内运行" >&2
  exit 1
fi

if [ -e "$DEST" ] && [ ! -f "$DEST/$MARKER" ]; then
  echo "槽位已被占用（非本皮肤）：$DEST" >&2
  echo "请先确认或删除该目录后再试" >&2
  exit 1
fi

mkdir -p "$DEST/assets/custom"

python3 - "$HERE" "$DEST" "$MARKER" <<'PY'
import os, shutil, sys, urllib.parse

here, dest, marker = sys.argv[1], sys.argv[2], sys.argv[3]

def local_url(abs_path):
    parts = [urllib.parse.quote(seg, safe="") for seg in abs_path.split("/") if seg]
    return "local-file://local/" + "/".join(parts)

# drop legacy single-wallpaper asset from older installs
_legacy = os.path.join(dest, "assets", "custom", "patronus-home.png")
if os.path.exists(_legacy):
    os.remove(_legacy)

# copy assets
for name in ("wall-1.png", "wall-2.png", "wall-3.png", "wall-4.png", "patronus-avatar.jpg"):
    src = os.path.join(here, "assets", "custom", name)
    dst = os.path.join(dest, "assets", "custom", name)
    if not os.path.exists(src):
        raise SystemExit(f"missing asset: {src}")
    if not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src)):
        shutil.copyfile(src, dst)

css = open(os.path.join(here, "skin.v2.css"), encoding="utf-8").read()
base = local_url(os.path.join(dest, "assets", "custom")) + "/"
out = css.replace("./assets/custom/", base)
if "./assets/custom/" in out:
    raise SystemExit("URL rewrite incomplete")
with open(os.path.join(dest, "skin.v2.css"), "w", encoding="utf-8") as f:
    f.write(out)
open(os.path.join(dest, marker), "w").write("patronus-night\n")
print(f"installed -> {dest}")
print(f"asset base -> {base}")
PY

cat <<'EOF'

完成。接下来：
  1. 重启 WorkBuddy 即加载新皮肤（无需调试端口，不做动态探测）
  2. 若外观当前不是「庄周捕蝶」，请在 设置 → 外观 点选它一次
  3. 想恢复官方外观：运行本目录的 uninstall.sh 清理槽位，然后重启或在外观切回「深色」

注意：主题名/封面仍显示官方「庄周捕蝶」——桌面端列表名字来自远端目录，本地改不了；
皮肤内容实际是 守护神·夜幕。日常推荐用 ./theme apply patronus-night（路径在 selector/config.json 配置）。
EOF
