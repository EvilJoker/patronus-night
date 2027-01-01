#!/usr/bin/env bash
# 一键发版：自检 → 递增版本（同步 theme.json / 角标 / 生成物）→ 打 tag → 推送；
# 之后 GitHub Actions 自动发布 npm（patronus-night）与 GitHub Release。
# 注意：父库 design/brand.json 的 version 也要同步为同一版本号，父库 build.py --check 才能继续通过。
set -euo pipefail

BUMP="${1:-patch}"
case "$BUMP" in
  patch|minor|major) ;;
  *) echo "用法: $0 [patch|minor|major]" >&2; exit 1 ;;
esac

cd "$(dirname "$0")/.."

branch=$(git branch --show-current)
if [ "$branch" != "main" ]; then
  echo "错误：请在 main 分支发版（当前 $branch）" >&2
  exit 1
fi

if [ -n "$(git status --porcelain)" ]; then
  echo "错误：工作区有未提交改动，请先提交再发版" >&2
  git status --short >&2
  exit 1
fi

echo "== 运行离线自检 =="
npm run check

echo "== 递增版本并打 tag ($BUMP) =="
npm version "$BUMP" -m "chore: release v%s"

echo "== 推送 main 与 tag =="
git push origin main --follow-tags

TAG="v$(node -p "require('./package.json').version")"
echo ""
echo "已推送 $TAG，GitHub Actions 将自动完成：自检 → 发布 npm → GitHub Release + .tgz"
echo "进度：https://github.com/EvilJoker/patronus-night/actions"
