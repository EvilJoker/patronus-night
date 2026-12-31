#!/bin/bash
# 卸载 WorkBuddy 槽位（只删除带本仓库标记的槽位目录）
set -euo pipefail
DEST="$HOME/.workbuddy/appearance-resources/theme-tpnzvm-1798192025000"
if [ ! -d "$DEST" ]; then
  echo "未安装（$DEST 不存在）"
  exit 0
fi
if [ ! -f "$DEST/.patronus-night" ] && [ ! -f "$DEST/.theme-applied.json" ]; then
  echo "$DEST 不是本仓库安装的槽位，拒绝删除" >&2
  exit 1
fi
python3 - "$DEST" <<'PY'
import shutil, sys
shutil.rmtree(sys.argv[1])
print("removed", sys.argv[1])
PY
echo "已卸载。若当前外观还停在「庄周捕蝶」，请在 外观 里切回「深色」或别的主题（或运行 ./theme restore）。"
