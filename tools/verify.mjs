#!/usr/bin/env node
/**
 * 发布前自检：版本一致性、npm 包清单、CLI 入口、皮肤资源与角标链接。
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const exists = (rel) => fs.existsSync(path.join(ROOT, rel));
const errors = [];
const ok = (cond, msg) => {
  if (!cond) errors.push(msg);
};

const pkg = JSON.parse(read('package.json'));
const theme = JSON.parse(read('theme.json'));
const gen = read('tools/design_generated.py');
const install = read('packages/workbuddy/install.mjs');
const css = read('packages/workbuddy/skin.v2.css');

const genVer = (gen.match(/^VERSION = "([^"]+)"/m) || [])[1];
const creditVer = (install.match(/VERSION:\s*'([^']+)'/) || [])[1];

ok(pkg.name === 'patronus-night', `package.json name 应为 patronus-night（当前 ${pkg.name}）`);
ok(theme.id === 'patronus-night', `theme.json id 应为 patronus-night（当前 ${theme.id}）`);
for (const [label, v] of [
  ['theme.json', theme.version],
  ['tools/design_generated.py', genVer],
  ['install.mjs CREDIT.VERSION', creditVer],
]) {
  ok(v === pkg.version, `版本不一致：package.json ${pkg.version} vs ${label} ${v}`);
}

ok(pkg.bin && pkg.bin['patronus-night'] === 'packages/workbuddy/install.mjs', 'package.json bin 应指向 packages/workbuddy/install.mjs');
ok(exists('packages/workbuddy/install.mjs'), '缺少 packages/workbuddy/install.mjs');
ok(install.startsWith('#!/usr/bin/env node'), 'install.mjs 缺少 node shebang');
ok(install.includes('registry.npmjs.org/patronus-night/latest'), 'install.mjs 检查更新未指向 patronus-night');
ok(install.includes('npmjs.com/package/patronus-night'), 'install.mjs 包主页未指向 patronus-night');
ok(install.includes('patronus-night/releases'), 'install.mjs Release 链接未指向 patronus-night');
ok((pkg.engines || {}).node === '>=22', 'package.json engines.node 应为 >=22');

const files = pkg.files || [];
for (const need of ['packages/workbuddy/install.mjs', 'packages/workbuddy/skin.v2.css', 'packages/workbuddy/assets/custom/']) {
  ok(files.includes(need), `package.json files 缺少 ${need}`);
}
ok(!files.some((f) => f.includes('dist/')), 'npm 包不应包含 dist/ 留档 zip');

ok(css.includes('patronus-night'), 'skin.v2.css 不是「守护神·夜幕」皮肤');
ok(css.includes(`v${pkg.version}`), `skin.v2.css 静态角标版本未对齐 v${pkg.version}`);
ok(css.includes('.wb-credit-lang-btn') && css.includes('wb-credit-langs'), 'skin.v2.css 缺少角标语言切换样式');
ok(css.includes('html:lang(en):not(:has(#wb-foyege-credit))::after'), 'skin.v2.css 缺少英文静态兜底角标');
ok(install.includes('dsh-theme-malfoy-credit-lang') === false && install.includes("'patronus-night-credit-lang'"), 'install.mjs 缺少角标语言偏好存储键');
ok(install.includes('FOYEGE · Author Links') && install.includes('Check for updates'), 'install.mjs 缺少英文角标文案');
ok(install.includes('Love it? Star it') && install.includes('Bilibili'), 'install.mjs 缺少英文点 Star/站点文案');
ok(!/data-wb-lang=\"\$\{lang\}\"/.test(install) && install.includes('data-wb-credit-lang=\"${lang}\"'), '角标根节点语言属性不能与按钮的 data-wb-lang 重名（会劫持 closest 命中）');

const refs = [...new Set([...css.matchAll(/\.\/assets\/custom\/([A-Za-z0-9._-]+)/g)].map((m) => m[1]))];
ok(refs.length > 0, 'skin.v2.css 未引用任何自定义资源');
for (const name of ['wall-1.png', 'wall-2.png', 'wall-3.png', 'wall-4.png', 'patronus-avatar.jpg']) {
  ok(refs.includes(name), `skin.v2.css 未引用 ${name}`);
}
for (const name of refs) {
  const rel = `packages/workbuddy/assets/custom/${name}`;
  ok(exists(rel), `缺少皮肤资源 ${rel}`);
  if (exists(rel)) ok(fs.statSync(path.join(ROOT, rel)).size > 1000, `资源文件过小 ${rel}`);
}

if (errors.length) {
  console.error('检查失败：');
  for (const e of errors) console.error('  ✗ ' + e);
  process.exit(1);
}
console.log(`检查通过：patronus-night@${pkg.version}（${refs.length} 个资源引用，npm 包内容就绪）`);
