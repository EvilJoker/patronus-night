# 开发与维护说明

写给想改皮肤、换壁纸或了解实现的人。普通用户看根目录的 [README](../README.md) 就够了。

## 目录结构

```
patronus-night/
├── README.md
├── LICENSE
├── package.json                # npm 包定义（`patronus-night`，bin 指向 install.mjs）
├── theme.json                  # 主题元信息（版本、配色、平台注册）
├── .github/workflows/          # CI（自检 + npm pack 预检）与 Release（tag v* 发 npm + GitHub Release）
├── preview/
│   ├── cover.png               # README 封面（干净的隔离实例截图）
│   ├── index.html              # 三方案可交互 demo（方案 A = 当前皮肤）
│   ├── wallpaper.png           # 封面壁纸（= wall-1）
│   ├── patronus.jpg            # 守护神头像裁图
│   └── wallpapers/wall-1..4.png  # 轮播用 4 张无水印壁纸（3840×2158）
├── packages/workbuddy/         # WorkBuddy 皮肤包
│   ├── install.mjs             # 跨平台安装器（npm 包 CLI 入口；Node.js 22+，零依赖）
│   ├── install.sh / uninstall.sh  # 早期 Linux 版槽位写入 / 清理脚本（Bash + Python 3）
│   ├── skin.v2.css             # 皮肤样式（相对资源路径）
│   └── assets/custom/          # 壁纸与头像
├── docs/DEVELOPING.md          # 本文件
└── tools/
    ├── gen_skin.py             # 由官方底稿 CSS 生成 skin.v2.css
    ├── apply_credit.py         # Linux：CDP 热替换 + 注入可点击角标
    ├── wb_skin_guard.py        # Linux：重启后自动恢复（配合 systemd 用户服务）
    ├── verify.mjs              # 发布前自检（npm run check）
    ├── sync-version.mjs        # npm version 钩子：同步各处版本号
    ├── release.sh              # 一键发版（npm version + push tag）
    └── design_generated.py     # 父库资产真源自动生成的常量，勿手改
```

## 与父库的关系（资产真源）

本仓库是「守护神·夜幕」主题家族的 **WorkBuddy 独立适配包**。设计资产（4 张壁纸、调色板、版本号、作者主页、GitHub 入口、轮播节奏）的唯一真源在父库 [EvilJoker/foyege-malfoy-theme](https://github.com/EvilJoker/foyege-malfoy-theme) 的 `design/` 与 `assets/`；DSH 适配包（npm `dsh-theme-malfoy`）也在那里。

- 改资产：在父库改 `design/*.json` 或 `assets/wall-*.png` → 在父库执行（可加 `--workbuddy-root` 指定本仓库路径，或设置环境变量 `PATRONUS_NIGHT_ROOT`）：

  ```sh
  python3 tools/build.py --sync --target workbuddy
  python3 tools/build.py --check           # 漂移校验
  ```

  会把壁纸同步到 `preview/wallpapers/` 与 `packages/workbuddy/assets/custom/`、重新生成 `tools/design_generated.py`；随后重跑本仓库的 `tools/gen_skin.py` 更新 `skin.v2.css`。
- 本仓库脚本运行时只读自带的 `design_generated.py`，不依赖父库路径。
- 例外：`packages/workbuddy/install.mjs` 顶部的 `CREDIT` 常量是 Node 侧单独维护的一份作者角标数据，改动 `design/brand.json` 的版本 / 社交链接 / GitHub 入口时需要手动同步（父库 `tools/build.py --check` 不校验这一处）。

## npm 分发与发版

- 包名 `patronus-night`：用户安装 / 还原都走 npm——`npx patronus-night`、`npx patronus-night --restore`（也支持 `npm i -g patronus-night` 后直接运行 `patronus-night`）。
- `package.json` 的 `files` 白名单只打包运行所需文件：`packages/workbuddy/install.mjs`、`packages/workbuddy/skin.v2.css`、`packages/workbuddy/assets/custom/`（4 张壁纸 + 头像）；`preview/`、`dist/`、`tools/`、`docs/` 不进 npm 包。`bin["patronus-night"]` 直接指向 `install.mjs`，要求 Node.js 22+。
- 自检：`npm run check`（`node --check install.mjs` + `tools/verify.mjs`）校验版本号一致（`package.json` / `theme.json` / `design_generated.py` / `install.mjs`）、npm 包清单、CSS 资源引用与角标链接。
- 发版：`npm run release:patch|minor|major`（`tools/release.sh`）→ `npm version` 触发 `tools/sync-version.mjs` 把新版本号同步到 `theme.json`、`design_generated.py`、`install.mjs`、`skin.v2.css`、`gen_skin.py`，并调用 `tools/sync-cover-version.py` 按 `package.json` 重绘 `preview/cover.png` 右下角角标版本号（封面不再写死版本；需 Pillow，可用 `COVER_PYTHON` 指定解释器，缺失时跳过不阻断发版）→ 打 `vX.Y.Z` tag 并推送 → GitHub Actions `release.yml` 校验 tag/版本、运行自检、发布 npm（优先 OIDC Trusted Publishing，否则仓库 Secret `NPM_TOKEN`）、确认 npm 可见、打包 `.tgz` 并创建 GitHub Release。
- 版本号需与父库 `design/brand.json` 的 `version` 保持一致（否则父库 `build.py --check` 会报 `design_generated.py` 漂移）。
- 新包首次发布时 npm 上还没有包设置页，无法先配 Trusted Publisher：首版需先用 npm token（仓库 Secret `NPM_TOKEN` 或本机 `npm publish`）发布，随后到 npm 包设置里绑定 Trusted Publisher（GitHub 仓库 `EvilJoker/patronus-night`、workflow `release.yml`）。

## 工作原理（WorkBuddy 主题机制）

- WorkBuddy 桌面端的外观列表只来自官方目录，没有本地/自定义皮肤导入入口；但选中的主题启动时会读
  `~/.workbuddy/appearance-resources/<resourceKey>-<updatedAt>/skin.v2.css` 这个本地槽位，并把应用中的 CSS 缓存在
  localStorage 的 `workbuddy.appearance.lastApplied.css`（JSON：`{resourceKey, css, identity}`）。下次启动优先读这份缓存。
- 本皮肤占用官方免费主题「庄周捕蝶」的槽位（`theme-tpnzvm-*`，updatedAt 随客户端/版本不同而异，所以安装器按前缀自动发现而不是写死目录名）。
- 皮肤是纯 CSS，没有 JS 入口；样式落在渲染层的 `document.adoptedStyleSheets[0]`。可点击的作者角标需要注入真实 DOM，只能经 CDP 完成。

### `packages/workbuddy/install.mjs` 做了什么

1. 在 `~/.workbuddy/appearance-resources/` 下找 `theme-tpnzvm-*` 槽位（优先已带 `.patronus-night` 标记的）。
2. 首次安装前把官方 `skin.css` / `skin.v2.css` 备份到 `~/.workbuddy/appearance-resources-backup/<slot>-official/`（`ORIGIN.txt` 标记来源）。
3. 把壁纸与头像复制进槽位的 `assets/custom/`，将 `skin.v2.css` 里的 `./assets/custom/` 改写成 `local-file://local/...` 绝对地址，写入 `skin.v2.css`、`skin.css` 和 `.patronus-night` 标记。
4. 探测 WorkBuddy 的 CDP 端口（`9222 / 9333 / 9230`，校验 `/json/version` 的 User-Agent 含 `WorkBuddy`），找到 `file:` 主窗口后：
   - 把当前 localStorage 里的官方缓存（不含 `patronus-night`）另存为 `lastApplied.official.json`，供还原用；
   - 用 `new CSSStyleSheet().replaceSync(css)` 热替换 `adoptedStyleSheets[0]`；
   - 把新 CSS 写回 localStorage 的 `lastApplied.css`，重启后保持皮肤；
   - 注入可点击角标 DOM `#wb-foyege-credit`（B站 / YouTube / X / GitHub 四行链接 + 心心点 Star 按钮 + 版本号 + 检查更新）。
5. `--no-apply`：只做 1–3 步（无 CDP 环境时用，重启后在「外观」里点一次「庄周捕蝶」即可看到皮肤）。
6. `--restore`：还原官方槽位文件、还原本地存储（有官方缓存备份则写回并热替换，否则移除缓存项）、注入的角标 DOM。

### 壁纸轮播

纯 CSS，在 `.teams-container` 上实现：

- 每张显示 60 秒，4 张一轮共 240 秒；切换处 2 秒交叉淡入淡出。
- `::before`（底层）承载偶数帧 1/3，`::after`（顶层）承载奇数帧 2/4 并做透明度淡入淡出；图像切换用 `@property` 注册的 `<image>` 自定义属性 `--wb-wall-a` / `--wb-wall-b` 做离散动画。
- 顺序与时长在 `skin.v2.css` 的 `@keyframes wb-wall-b-swap / wb-wall-a-swap / wb-wall-a-fade` 里；换图需替换 `preview/wallpapers/wall-1..4.png` 后重跑生成脚本。

### 作者角标的两层形态

- **静态兜底**（纯 CSS，`html::after` 伪元素）：低透明度文本，含标题、各站点地址、GitHub、♥ 喜欢就点个 Star、版本号；不可点击。文案由父库 `build.py` 的 `wb_credit_lines()` 生成到 `CREDIT_CSS_CONTENT`。若页面声明 `lang="en"` 且没有可点击 DOM，`html:lang(en):not(:has(#wb-foyege-credit))::after` 会换成英文版（`CREDIT_CSS_CONTENT_EN`，Bilibili / Love it? Star it）。
- **可点击版**：`install.mjs`（或 Linux 的 `tools/apply_credit.py`）注入 DOM `#wb-foyege-credit`，每行是一个 `<a>`，心心胶囊 `.wb-credit-star` 与 GitHub 行指向同一仓库链接，带 `@keyframes wb-credit-heartbeat` 心跳（`prefers-reduced-motion` 时静止）；「检查更新」点击时请求 npm registry 对比 npm 包 `patronus-night` 的最新版本。CSS 中 `html:has(#wb-foyege-credit)::after { content: none !important }` 自动隐藏静态兜底，避免重复。
- **中 / 英语言切换**：角标底部有「中文 / EN」两个按钮（`.wb-credit-langs` 组内的 `.wb-credit-lang-btn`，选中态 `aria-pressed="true"`）。初始语言跟随 `navigator.language`（zh 开头为中文，其余英文）；用户点击后写入 `localStorage` 的 `patronus-night-credit-lang`，之后以手动选择为准。切换会重绘整张角标的文案（标题、站点名、点 Star、检查更新按钮、检查结果与链接 title），不改变安装流程，也不改主题槽位文件。

## 重新生成皮肤

```sh
python3 tools/gen_skin.py            # 生成到 packages/workbuddy/
python3 tools/gen_skin.py --out DIR  # 生成到其他目录
```

默认底稿是 WorkBuddy 官方浅色主题「折枝」的槽位 CSS：`~/.workbuddy/appearance-resources/theme-touwj6-1795775832000/skin.v2.css`；可用 `--base-css` 或环境变量 `WB_BASE_THEME_CSS` 指定其他文件。脚本同时是把模板里的角标 CSS 与 `skin.v2.css` 对齐的校验点——改了 `skin.v2.css` 的角标样式要同步改 `gen_skin.py` 模板。

## 早期 Linux 方案（保留备查）

`install.mjs` 之前，Linux 上分三步走，现在新用户不再需要：

- `packages/workbuddy/install.sh` / `uninstall.sh`：只写槽位文件（`local-file://` 绝对地址），不热应用、不写启动缓存。
- `tools/apply_credit.py`：需额外安装 `websocket-client`，通过 CDP 热替换样式并注入角标；`--rollback` 移除 DOM 角标。CDP 端口 `9333 / 9230`。
- `tools/wb_skin_guard.py` + systemd 用户服务 `wb-skin-guard.service`：常驻轮询，按 WorkBuddy 主进程 `starttime` 识别新实例，在 CDP 就绪后自动跑一次 `apply_credit.py`，解决重启丢皮肤的问题（因为当时没写 localStorage 缓存）。
  ```bash
  systemctl --user status wb-skin-guard.service
  journalctl --user -u wb-skin-guard.service
  python3 tools/wb_skin_guard.py --status
  ```
