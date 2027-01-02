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
  VERSION: '0.2.0',
  CREDIT_TITLE: 'FOYEGE · 作者主页',
  PKG: 'patronus-night',
  REGISTRY_LATEST: 'https://registry.npmjs.org/patronus-night/latest',
  PKG_URL: 'https://www.npmjs.com/package/patronus-night',
  RELEASES_URL: 'https://github.com/EvilJoker/patronus-night/releases',
  // [label, url, href, title]；英文版见 SOCIALS_EN（站点名 Bilibili 等）
  SOCIALS: [
    ['B站', 'space.bilibili.com/1383971575', 'https://space.bilibili.com/1383971575', 'FOYEGE · 哔哩哔哩'],
    ['YouTube', '@Fo_yege1664', 'https://www.youtube.com/@Fo_yege1664', 'FOYEGE · YouTube'],
    ['X', 'x.com/Foyege24', 'https://x.com/Foyege24', 'FOYEGE · X'],
  ],
  SOCIALS_EN: [
    ['Bilibili', 'space.bilibili.com/1383971575', 'https://space.bilibili.com/1383971575', 'FOYEGE · Bilibili'],
    ['YouTube', '@Fo_yege1664', 'https://www.youtube.com/@Fo_yege1664', 'FOYEGE · YouTube'],
    ['X', 'x.com/Foyege24', 'https://x.com/Foyege24', 'FOYEGE · X'],
  ],
  GITHUB: {
    label: 'GitHub',
    url: 'github.com/EvilJoker/patronus-night',
    href: 'https://github.com/EvilJoker/patronus-night',
    title: 'EvilJoker/patronus-night · GitHub',
    starText: '喜欢就点个 Star',
    starTextEn: 'Love it? Star it',
    starTitle: '打开 GitHub 为「守护神·夜幕」点一个 Star',
    starTitleEn: 'Open GitHub and star Patronus Night',
  },
  // 角标中 / 英两套界面文案（真源：父库 design/brand.json 的 i18n）
  I18N: {
    zh: {
      creditTitle: 'FOYEGE · 作者主页',
      check: '检查更新',
      checkTitle: '检查 npm 上的最新版本',
      checking: '检查中…',
      latest: '已是最新版本',
      newVersion: '发现新版本 v{latest} · ',
      updateLink: '前往更新',
      failed: '检查失败 · ',
      releasesLink: '查看发布页',
      langGroup: '切换角标语言',
      langZh: '中文',
      langEn: 'EN',
      langZhTitle: '切换为中文',
      langEnTitle: 'Switch to English',
    },
    en: {
      creditTitle: 'FOYEGE · Author Links',
      check: 'Check for updates',
      checkTitle: 'Check the latest version on npm',
      checking: 'Checking…',
      latest: "You're up to date",
      newVersion: 'New version v{latest} · ',
      updateLink: 'Update now',
      failed: 'Check failed · ',
      releasesLink: 'View releases',
      langGroup: 'Switch badge language',
      langZh: '中文',
      langEn: 'EN',
      langZhTitle: '切换为中文',
      langEnTitle: 'Switch to English',
    },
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

function buildDom(lang = 'zh') {
  const c = CREDIT;
  const g = c.GITHUB;
  const t = c.I18N[lang] || c.I18N.zh;
  const socials = lang === 'en' ? c.SOCIALS_EN : c.SOCIALS;
  const rows = socials.map(
    ([label, url, href, title]) =>
      `<a class="wb-credit-row" href="${href}" target="_blank" rel="noopener noreferrer" title="${title}">` +
      `<span class="wb-credit-site">${label}</span><span class="wb-credit-url">${url}</span></a>`,
  ).join('');
  const ghRow =
    `<a class="wb-credit-row" href="${g.href}" target="_blank" rel="noopener noreferrer" title="${g.title}">` +
    `<span class="wb-credit-site">${g.label}</span><span class="wb-credit-url">${g.url}</span></a>`;
  const starText = lang === 'en' ? g.starTextEn : g.starText;
  const starTitle = lang === 'en' ? g.starTitleEn : g.starTitle;
  const star =
    `<a class="wb-credit-star" href="${g.href}" target="_blank" rel="noopener noreferrer" title="${starTitle}">` +
    `<span class="wb-credit-heart" aria-hidden="true">♥</span><span class="wb-credit-star-text">${starText}</span></a>`;
  return (
    `<div id="${BADGE_ID}" data-plugin="patronus-night" data-wb-credit-lang="${lang}">` +
    `<div class="wb-credit-title">${t.creditTitle}</div>${rows}${ghRow}${star}` +
    `<div class="wb-credit-foot"><span class="wb-credit-ver">v${c.VERSION}</span>` +
    `<span class="wb-credit-langs" role="group" aria-label="${t.langGroup}">` +
    `<button type="button" class="wb-credit-lang-btn" data-wb-lang="zh" aria-pressed="${lang === 'zh'}" title="${t.langZhTitle}">${t.langZh}</button>` +
    `<button type="button" class="wb-credit-lang-btn" data-wb-lang="en" aria-pressed="${lang === 'en'}" title="${t.langEnTitle}">${t.langEn}</button>` +
    `</span>` +
    `<button type="button" class="wb-credit-check" data-wb-check title="${t.checkTitle}">${t.check}</button></div>` +
    `<div class="wb-credit-status" aria-live="polite" hidden></div></div>`
  );
}

function badgeExpr() {
  const c = CREDIT;
  return `(function(){
    var el=document.getElementById(${JSON.stringify(BADGE_ID)}); if(el) el.remove();
    var d=document.createElement('div'); d.innerHTML=${JSON.stringify(buildDom('zh'))};
    el=d.firstElementChild; document.body.append(el);
    var V=${JSON.stringify(c.VERSION)};
    var I18N=${JSON.stringify(c.I18N)};
    var LANG_KEY='patronus-night-credit-lang';
    function readStored(){ try{ var v=localStorage.getItem(LANG_KEY); return v==='zh'||v==='en'?v:null; }catch(e){ return null; } }
    function sysLang(){ return /^zh/i.test(String((navigator && navigator.language) || '')) ? 'zh' : 'en'; }
    var lang=readStored()||sysLang();
    function T(key, extra){ var s=(I18N[lang]&&I18N[lang][key])||I18N.zh[key]||''; if(extra && extra.latest!==undefined) s=s.replace('{latest}', String(extra.latest)); return s; }
    function render(){
      var g=${JSON.stringify(c.GITHUB)};
      var socials=lang==='en'?${JSON.stringify(c.SOCIALS_EN)}:${JSON.stringify(c.SOCIALS)};
      var rows=socials.map(function(r){
        return '<a class="wb-credit-row" href="'+r[2]+'" target="_blank" rel="noopener noreferrer" title="'+r[3]+'">'+
          '<span class="wb-credit-site">'+r[0]+'</span><span class="wb-credit-url">'+r[1]+'</span></a>';
      }).join('');
      var gh='<a class="wb-credit-row" href="'+g.href+'" target="_blank" rel="noopener noreferrer" title="'+g.title+'">'+
        '<span class="wb-credit-site">'+g.label+'</span><span class="wb-credit-url">'+g.url+'</span></a>';
      var starText=lang==='en'?g.starTextEn:g.starText;
      var starTitle=lang==='en'?g.starTitleEn:g.starTitle;
      var star='<a class="wb-credit-star" href="'+g.href+'" target="_blank" rel="noopener noreferrer" title="'+starTitle+'">'+
        '<span class="wb-credit-heart" aria-hidden="true">♥</span><span class="wb-credit-star-text">'+starText+'</span></a>';
      el.setAttribute('data-wb-credit-lang', lang);
      el.innerHTML='<div class="wb-credit-title">'+T('creditTitle')+'</div>'+rows+gh+star+
        '<div class="wb-credit-foot"><span class="wb-credit-ver">v'+V+'</span>'+
        '<span class="wb-credit-langs" role="group" aria-label="'+T('langGroup')+'">'+
        '<button type="button" class="wb-credit-lang-btn" data-wb-lang="zh" aria-pressed="'+(lang==='zh')+'" title="'+T('langZhTitle')+'">'+T('langZh')+'</button>'+
        '<button type="button" class="wb-credit-lang-btn" data-wb-lang="en" aria-pressed="'+(lang==='en')+'" title="'+T('langEnTitle')+'">'+T('langEn')+'</button>'+
        '</span>'+
        '<button type="button" class="wb-credit-check" data-wb-check title="'+T('checkTitle')+'">'+T('check')+'</button></div>'+
        '<div class="wb-credit-status" aria-live="polite" hidden></div>';
    }
    function cmp(a,b){var pa=String(a).split('.').map(function(n){return parseInt(n,10)||0}),pb=String(b).split('.').map(function(n){return parseInt(n,10)||0});
      for(var i=0;i<Math.max(pa.length,pb.length);i++){var d=(pa[i]||0)-(pb[i]||0); if(d) return d} return 0;}
    render();
    el.addEventListener('click', async function(e){
      var lb=e.target && e.target.closest && e.target.closest('[data-wb-lang]');
      if(lb){ var n=lb.getAttribute('data-wb-lang'); if(n==='zh'||n==='en'){ lang=n; try{localStorage.setItem(LANG_KEY,n)}catch(_){} render(); } return; }
      var btn=e.target && e.target.closest && e.target.closest('[data-wb-check]');
      if(!btn) return;
      var st=el.querySelector('.wb-credit-status');
      if(!st) return;
      btn.disabled=true; st.hidden=false; st.textContent=T('checking');
      try{
        var resp=await fetch(${JSON.stringify(c.REGISTRY_LATEST)},{cache:'no-store'});
        if(!resp.ok) throw new Error('HTTP '+resp.status);
        var data=await resp.json(); var latest=String(data.version||'');
        if(cmp(latest,V)>0){ st.innerHTML=T('newVersion',{latest:latest})+'<a href="'+${JSON.stringify(c.PKG_URL)}+'" target="_blank" rel="noopener noreferrer">'+T('updateLink')+'</a>'; }
        else st.textContent=T('latest');
      }catch(err){
        st.innerHTML=T('failed')+'<a href="'+${JSON.stringify(c.RELEASES_URL)}+'" target="_blank" rel="noopener noreferrer">'+T('releasesLink')+'</a>';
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
