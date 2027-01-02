#!/usr/bin/env node
/**
 * 守护神·夜幕（patronus-night）· WorkBuddy 桌面端皮肤安装器
 *
 * 跨平台：Windows / macOS / Linux；需要 Node.js 22+（内置 fetch / WebSocket），零第三方依赖。
 *
 * 发布：npm 包 `patronus-night`（`npx patronus-night` 即下载并运行本脚本）。
 *
 * 用法：
 *   npx patronus-night            安装（或更新）并立即生效
 *   npx patronus-night --no-apply 只写入主题槽位，下次启动生效
 *   npx patronus-night --restore  还原官方「庄周捕蝶」主题
 *   npx patronus-night --version  显示版本
 *   npx patronus-night --help     显示帮助
 *
 * 流程：
 *   1. 找到 WorkBuddy 已下载的官方主题槽位 ~/.workbuddy/appearance-resources/theme-tpnzvm-*
 *      （外观里的「庄周捕蝶」），首次安装前备份官方 CSS；
 *   2. 把壁纸、头像和皮肤 CSS 写进槽位，资源路径改写成 local-file:// 绝对地址；
 *   3. 若 WorkBuddy 正在运行：经本地调试端口热替换样式、注入可点击作者角标，
 *      并把 CSS 写进启动缓存（localStorage），重启后皮肤仍在。
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HOME = os.homedir();
// 默认安装到 ~/.workbuddy；设置 WORKBUDDY_CONFIG_DIR 可指向隔离的演示/测试配置目录。
const CONFIG_ROOT = process.env.WORKBUDDY_CONFIG_DIR?.trim() || path.join(HOME, '.workbuddy');
const RES_DIR = path.join(CONFIG_ROOT, 'appearance-resources');
const BACKUP_ROOT = path.join(CONFIG_ROOT, 'appearance-resources-backup');
const SLOT_PREFIX = 'theme-tpnzvm-'; // 官方免费主题「庄周捕蝶」
const MARKER = '.patronus-night';
const LAST_APPLIED_KEY = 'workbuddy.appearance.lastApplied.css';
const BADGE_ID = 'wb-foyege-credit';
const ASSETS = ['wall-1.png', 'wall-2.png', 'wall-3.png', 'wall-4.png', 'patronus-avatar.jpg'];
const ENV_DEBUG_PORT = Number(process.env.WORKBUDDY_REMOTE_DEBUGGING_PORT || 0);
const CDP_PORTS = [ENV_DEBUG_PORT, 9222, 9333, 9230].filter((p) => Number.isInteger(p) && p > 0);

// 作者角标数据。真源在父库 foyege-malfoy-theme 的 design/brand.json
// （tools/build.py 会同步到 tools/design_generated.py；改版本或链接时两处一起改）。
const CREDIT = {
  VERSION: '0.1.2',
  CREDIT_TITLE: 'FOYEGE · 作者主页',
  PKG: 'patronus-night',
  REGISTRY_LATEST: 'https://registry.npmjs.org/patronus-night/latest',
  PKG_URL: 'https://www.npmjs.com/package/patronus-night',
  RELEASES_URL: 'https://github.com/EvilJoker/patronus-night/releases',
  SOCIALS: [
    ['B站', 'space.bilibili.com/1383971575', 'https://space.bilibili.com/1383971575', 'FOYEGE · 哔哩哔哩'],
    ['YouTube', '@Fo_yege1664', 'https://www.youtube.com/@Fo_yege1664', 'FOYEGE · YouTube'],
    ['X', 'x.com/Foyege24', 'https://x.com/Foyege24', 'FOYEGE · X'],
  ],
  GITHUB: {
    label: 'GitHub',
    url: 'github.com/EvilJoker/patronus-night',
    href: 'https://github.com/EvilJoker/patronus-night',
    title: 'EvilJoker/patronus-night · GitHub',
    starText: '喜欢就点个 Star',
    starTitle: '打开 GitHub 为「守护神·夜幕」点一个 Star',
  },
};

const args = process.argv.slice(2);
const RESTORE = args.includes('--restore');
const NO_APPLY = args.includes('--no-apply');
const HELP = args.includes('--help') || args.includes('-h');
const SHOW_VERSION = args.includes('--version') || args.includes('-v');

const USAGE = `守护神·夜幕（patronus-night）· WorkBuddy 桌面皮肤

用法：
  npx patronus-night             安装（或更新）并立即生效
  npx patronus-night --no-apply  只写入主题槽位，下次启动生效
  npx patronus-night --restore   还原官方「庄周捕蝶」主题
  npx patronus-night --version   显示版本
  npx patronus-night --help      显示本帮助

环境变量：
  WORKBUDDY_CONFIG_DIR             自定义 WorkBuddy 配置目录（默认 ~/.workbuddy）
  WORKBUDDY_REMOTE_DEBUGGING_PORT  WorkBuddy 远程调试端口（默认依次探测 9222 / 9333 / 9230）`;

const say = (msg) => console.log('  ' + msg);
const step = (msg) => console.log('· ' + msg);
const die = (msg) => {
  console.error('✗ ' + msg);
  process.exit(1);
};

// ── 槽位与文件 ────────────────────────────────────────────────────────
function findSlot() {
  if (!fs.existsSync(RES_DIR)) {
    die(`找不到 WorkBuddy 主题目录：${RES_DIR}\n  请先安装并打开 WorkBuddy 桌面端。`);
  }
  const dirs = fs
    .readdirSync(RES_DIR)
    .filter((n) => n.startsWith(SLOT_PREFIX) && fs.statSync(path.join(RES_DIR, n)).isDirectory());
  if (!dirs.length) {
    die(
      '还没有「庄周捕蝶」主题槽位。\n' +
        '  请打开 WorkBuddy → 设置 → 外观，点一次「庄周捕蝶」，再重新运行本命令。',
    );
  }
  const ours = dirs.find((d) => fs.existsSync(path.join(RES_DIR, d, MARKER)));
  return ours || dirs.sort()[dirs.length - 1];
}

const backupDir = (slot) => path.join(BACKUP_ROOT, slot + '-official');

function backupOfficial(slot) {
  const src = path.join(RES_DIR, slot);
  const dst = backupDir(slot);
  if (fs.existsSync(path.join(dst, 'skin.v2.css.bak'))) return dst;
  fs.mkdirSync(dst, { recursive: true });
  for (const name of ['skin.css', 'skin.v2.css']) {
    const f = path.join(src, name);
    if (fs.existsSync(f)) fs.copyFileSync(f, path.join(dst, name + '.bak'));
  }
  fs.writeFileSync(
    path.join(dst, 'ORIGIN.txt'),
    `Official WorkBuddy theme cache backup for ${slot}\n`,
    'utf8',
  );
  return dst;
}

function toLocalFileUrl(absPath) {
  const segments = absPath
    .replace(/\\/g, '/')
    .split('/')
    .filter(Boolean)
    .map(encodeURIComponent);
  return 'local-file://local/' + segments.join('/');
}

function installSlot(slot) {
  const dest = path.join(RES_DIR, slot);
  if (!fs.existsSync(path.join(dest, MARKER))) backupOfficial(slot);

  const custom = path.join(dest, 'assets', 'custom');
  fs.mkdirSync(custom, { recursive: true });
  for (const name of ASSETS) {
    const src = path.join(HERE, 'assets', 'custom', name);
    if (!fs.existsSync(src)) die(`缺少皮肤资源：${src}`);
    const dst = path.join(custom, name);
    if (!fs.existsSync(dst) || fs.statSync(dst).size !== fs.statSync(src).size) {
      fs.copyFileSync(src, dst);
    }
  }

  let css = fs.readFileSync(path.join(HERE, 'skin.v2.css'), 'utf8');
  if (!css.includes('patronus-night')) die('skin.v2.css 不是「守护神·夜幕」皮肤文件。');
  css = css.split('./assets/custom/').join(toLocalFileUrl(custom) + '/');
  if (css.includes('./assets/custom/')) die('资源路径改写失败。');

  fs.writeFileSync(path.join(dest, 'skin.v2.css'), css, 'utf8');
  fs.writeFileSync(path.join(dest, 'skin.css'), css, 'utf8');
  fs.writeFileSync(path.join(dest, MARKER), 'patronus-night\n', 'utf8');
  return { dest, css };
}

function removeInstalledFiles(slot) {
  const dest = path.join(RES_DIR, slot);
  const bak = backupDir(slot);
  const cssBak = path.join(bak, 'skin.v2.css.bak');
  if (!fs.existsSync(cssBak)) die(`没有找到官方主题备份，无法还原：${bak}`);
  fs.copyFileSync(cssBak, path.join(dest, 'skin.v2.css'));
  const skinBak = path.join(bak, 'skin.css.bak');
  if (fs.existsSync(skinBak)) fs.copyFileSync(skinBak, path.join(dest, 'skin.css'));
  for (const name of ASSETS) {
    const f = path.join(dest, 'assets', 'custom', name);
    if (fs.existsSync(f)) fs.rmSync(f);
  }
  const marker = path.join(dest, MARKER);
  if (fs.existsSync(marker)) fs.rmSync(marker);
}

// ── WorkBuddy 调试端口（CDP）──────────────────────────────────────────
async function fetchJson(url, ms = 1200) {
  const res = await fetch(url, { signal: AbortSignal.timeout(ms) });
  if (!res.ok) throw new Error('HTTP ' + res.status);
  return res.json();
}

async function findWorkBuddyPage() {
  for (const port of CDP_PORTS) {
    try {
      const ver = await fetchJson(`http://127.0.0.1:${port}/json/version`);
      if (!String(ver['User-Agent'] || '').includes('WorkBuddy')) continue;
      const pages = await fetchJson(`http://127.0.0.1:${port}/json/list`);
      const page = pages.find((p) => p.type === 'page' && String(p.url || '').startsWith('file:'));
      if (page && page.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
    } catch {
      // 端口没开或不是 WorkBuddy，试下一个
    }
  }
  return null;
}

function connectCdp(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    const pending = new Map();
    let seq = 0;
    ws.addEventListener('open', () =>
      resolve({
        eval: (expression) =>
          new Promise((res, rej) => {
            const id = ++seq;
            pending.set(id, { res, rej });
            ws.send(
              JSON.stringify({
                id,
                method: 'Runtime.evaluate',
                params: { expression, returnByValue: true, awaitPromise: true },
              }),
            );
          }),
        close: () => ws.close(),
      }),
    );
    ws.addEventListener('error', () => reject(new Error('无法连接 WorkBuddy 调试端口')));
    ws.addEventListener('message', (m) => {
      let msg;
      try {
        msg = JSON.parse(m.data);
      } catch {
        return;
      }
      const p = msg.id && pending.get(msg.id);
      if (!p) return;
      pending.delete(msg.id);
      if (msg.error) p.rej(new Error(msg.error.message || 'CDP error'));
      else p.res(msg.result && msg.result.result ? msg.result.result.value : undefined);
    });
  });
}

const sheetExpr = (css) =>
  `(function(){var a=document.adoptedStyleSheets||[];var s=new CSSStyleSheet();s.replaceSync(${JSON.stringify(css)});` +
  `if(a.length){var n=Array.from(a);n[0]=s;document.adoptedStyleSheets=n;}else{document.adoptedStyleSheets=[s];}` +
  `return JSON.stringify({rules:s.cssRules.length});})()`;

function buildDom() {
  const c = CREDIT;
  const g = c.GITHUB;
  const rows = c.SOCIALS.map(
    ([label, url, href, title]) =>
      `<a class="wb-credit-row" href="${href}" target="_blank" rel="noopener noreferrer" title="${title}">` +
      `<span class="wb-credit-site">${label}</span><span class="wb-credit-url">${url}</span></a>`,
  ).join('');
  const ghRow =
    `<a class="wb-credit-row" href="${g.href}" target="_blank" rel="noopener noreferrer" title="${g.title}">` +
    `<span class="wb-credit-site">${g.label}</span><span class="wb-credit-url">${g.url}</span></a>`;
  const star =
    `<a class="wb-credit-star" href="${g.href}" target="_blank" rel="noopener noreferrer" title="${g.starTitle}">` +
    `<span class="wb-credit-heart" aria-hidden="true">♥</span><span class="wb-credit-star-text">${g.starText}</span></a>`;
  return (
    `<div id="${BADGE_ID}" data-plugin="patronus-night">` +
    `<div class="wb-credit-title">${c.CREDIT_TITLE}</div>${rows}${ghRow}${star}` +
    `<div class="wb-credit-foot"><span class="wb-credit-ver">v${c.VERSION}</span>` +
    `<button type="button" class="wb-credit-check" data-wb-check title="检查 npm 上的最新版本">检查更新</button></div>` +
    `<div class="wb-credit-status" aria-live="polite" hidden></div></div>`
  );
}

function badgeExpr() {
  const c = CREDIT;
  return `(function(){
    var el=document.getElementById(${JSON.stringify(BADGE_ID)}); if(el) el.remove();
    var d=document.createElement('div'); d.innerHTML=${JSON.stringify(buildDom())};
    el=d.firstElementChild; document.body.append(el);
    var V=${JSON.stringify(c.VERSION)};
    function cmp(a,b){var pa=String(a).split('.').map(function(n){return parseInt(n,10)||0}),pb=String(b).split('.').map(function(n){return parseInt(n,10)||0});
      for(var i=0;i<Math.max(pa.length,pb.length);i++){var d=(pa[i]||0)-(pb[i]||0); if(d) return d} return 0;}
    el.addEventListener('click', async function(e){
      var btn=e.target && e.target.closest && e.target.closest('[data-wb-check]');
      if(!btn) return;
      var st=el.querySelector('.wb-credit-status');
      btn.disabled=true; st.hidden=false; st.textContent='检查中…';
      try{
        var resp=await fetch(${JSON.stringify(c.REGISTRY_LATEST)},{cache:'no-store'});
        if(!resp.ok) throw new Error('HTTP '+resp.status);
        var data=await resp.json(); var latest=String(data.version||'');
        if(cmp(latest,V)>0){ st.innerHTML='发现新版本 v'+latest+' · <a href="'+${JSON.stringify(c.PKG_URL)}+'" target="_blank" rel="noopener noreferrer">前往更新</a>'; }
        else st.textContent='已是最新版本';
      }catch(err){
        st.innerHTML='检查失败 · <a href="'+${JSON.stringify(c.RELEASES_URL)}+'" target="_blank" rel="noopener noreferrer">查看发布页</a>';
      }finally{ btn.disabled=false; }
    });
    return JSON.stringify({links:el.querySelectorAll('a').length});
  })()`;
}

async function applyLive(css, slot) {
  const wsUrl = await findWorkBuddyPage();
  if (!wsUrl) return false;
  const client = await connectCdp(wsUrl);
  try {
    const raw = await client.eval(`localStorage.getItem(${JSON.stringify(LAST_APPLIED_KEY)})`);
    let entry = null;
    try {
      entry = raw ? JSON.parse(raw) : null;
    } catch {
      entry = null;
    }
    if (!entry || typeof entry.css !== 'string') {
      say('还未在「外观」里应用过主题，跳过即时生效。');
      say('请重启 WorkBuddy，然后在 设置 → 外观 里点选「庄周捕蝶」。');
      return true;
    }
    if (!entry.css.includes('patronus-night')) {
      // 首次替换前留一份官方启动缓存，供 --restore 还原
      const bakFile = path.join(backupDir(slot), 'lastApplied.official.json');
      if (!fs.existsSync(bakFile)) fs.writeFileSync(bakFile, raw, 'utf8');
    }
    await client.eval(sheetExpr(css));
    await client.eval(
      `(function(){var k=${JSON.stringify(LAST_APPLIED_KEY)};var o=JSON.parse(localStorage.getItem(k));` +
        `o.css=${JSON.stringify(css)};localStorage.setItem(k,JSON.stringify(o));return true;})()`,
    );
    await client.eval(badgeExpr());
    return true;
  } finally {
    client.close();
  }
}

async function restoreLive(slot) {
  const wsUrl = await findWorkBuddyPage();
  if (!wsUrl) {
    say('WorkBuddy 当前没有运行，跳过界面还原。');
    say('稍后启动 WorkBuddy；若仍显示皮肤，请在外观里重新点选一次「庄周捕蝶」。');
    return;
  }
  const client = await connectCdp(wsUrl);
  try {
    const bakFile = path.join(backupDir(slot), 'lastApplied.official.json');
    let officialCss = '';
    if (fs.existsSync(bakFile)) {
      const officialRaw = fs.readFileSync(bakFile, 'utf8');
      await client.eval(
        `localStorage.setItem(${JSON.stringify(LAST_APPLIED_KEY)}, ${JSON.stringify(officialRaw)}); true`,
      );
      try {
        officialCss = JSON.parse(officialRaw).css || '';
      } catch {
        officialCss = '';
      }
    } else {
      await client.eval(`localStorage.removeItem(${JSON.stringify(LAST_APPLIED_KEY)}); true`);
      // 没留到官方启动缓存时，用备份的官方槽位 CSS 先把界面换回去
      const cssBak = path.join(backupDir(slot), 'skin.v2.css.bak');
      if (fs.existsSync(cssBak)) officialCss = fs.readFileSync(cssBak, 'utf8');
    }
    if (officialCss) await client.eval(sheetExpr(officialCss));
    await client.eval(
      `(function(){var el=document.getElementById(${JSON.stringify(BADGE_ID)}); if(el) el.remove(); return true;})()`,
    );
    say('界面已还原为官方主题。');
  } finally {
    client.close();
  }
}

// ── 主流程 ────────────────────────────────────────────────────────────
async function main() {
  if (HELP) {
    console.log(USAGE);
    return;
  }
  if (SHOW_VERSION) {
    console.log(CREDIT.VERSION);
    return;
  }
  if (typeof fetch === 'undefined' || typeof WebSocket === 'undefined') {
    die(`需要 Node.js 22 或更新版本（当前 ${process.version}）。`);
  }

  if (RESTORE) {
    const slot = findSlot();
    if (!NO_APPLY) await restoreLive(slot);
    removeInstalledFiles(slot);
    step('已还原官方「庄周捕蝶」主题，重启 WorkBuddy 后完全生效。');
    return;
  }

  const slot = findSlot();
  const { dest, css } = installSlot(slot);
  step(`皮肤已写入：${dest}`);
  if (!NO_APPLY && (await applyLive(css, slot))) {
    step('皮肤已立即生效，重启 WorkBuddy 后仍会保留。');
  } else if (NO_APPLY) {
    say('已跳过即时生效，重启 WorkBuddy 后皮肤生效。');
  } else {
    say('没有检测到正在运行的 WorkBuddy，重启后皮肤生效；');
    say('若外观没有变化，请在「设置 → 外观」点选「庄周捕蝶」，或保持 WorkBuddy 运行再执行一次本命令。');
  }
}

main().catch((err) => die(err && err.message ? err.message : String(err)));
