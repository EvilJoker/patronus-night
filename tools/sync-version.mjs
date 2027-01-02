#!/usr/bin/env node
/**
 * npm version 钩子：把 package.json 的新版本号同步到主题元数据、角标与生成产物。
 * 旧版本号从 theme.json 读取（此时 npm 只改了 package.json）。
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');

const pkg = JSON.parse(read('package.json'));
const theme = JSON.parse(read('theme.json'));
const next = pkg.version;
const prev = theme.version;

if (!next || !prev || prev === next) {
  console.log(`版本号无需同步（${next}）`);
  process.exit(0);
}

const targets = [
  'theme.json',
  'tools/design_generated.py',
  'packages/workbuddy/install.mjs',
  'packages/workbuddy/skin.v2.css',
  'tools/gen_skin.py',
];

for (const rel of targets) {
  const file = path.join(ROOT, rel);
  const src = fs.readFileSync(file, 'utf8');
  const out = src.split(prev).join(next);
  if (out !== src) fs.writeFileSync(file, out, 'utf8');
}
console.log(`版本号已同步：${prev} -> ${next}（${targets.length} 个文件）`);

// 封面角标中的版本号由 Python 脚本按 package.json 重绘，避免写死过期
const py = process.env.COVER_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const cover = spawnSync(py, [path.join(ROOT, 'tools/sync-cover-version.py')], { stdio: 'inherit' });
if (cover.error) {
  console.warn(`封面版本号同步跳过（${cover.error.message}）`);
}
