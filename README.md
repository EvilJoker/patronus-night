# 守护神·夜幕（Patronus Night）

方案 A（沉浸全屏），从 `~/Desktop/图片/守护-AI超分.png` 取色，原稿 `12月27日.png`。

- 底色：夜幕 `#0B131A`，面板 `#162531`
- 主色：月光银蓝 `#9FC3DE`
- 焦点：灯笼暖金 `#F0A868`（只用于发送键、选中态、代码字符串）
- 文字：`#EAF2F8`

## 目录

- `preview/index.html` — 三方案可交互 demo（A 为当前选定方案）
- `preview/wallpaper.png` — 封面壁纸（3840×2158，逐字节复制自无水印版 `守护-AI超分.png`，未压缩）
- `preview/wallpapers/wall-1.png` ~ `wall-4.png` — 轮播用的 4 张无水印壁纸（3840×2158，未压缩）：1 守护-AI超分、2 马尔芙特写、3 跳舞跳舞、4 奔跑
- `preview/patronus.jpg` — 守护神头像裁图
- `packages/workbuddy/` — WorkBuddy 皮肤包（用 `themes/theme ui` 选择器应用，重启生效）
- `tools/design_generated.py` — 由父库资产真源自动生成的常量（版本 / 角标 / 社交链接 / 调色板 / 壁纸哈希），**勿手改**

## 多平台关系（资产真源）

本仓库是「守护神·夜幕」主题家族的 **WorkBuddy 独立适配包**。设计资产（4 张壁纸、调色板、版本号、作者主页、轮播节奏）的唯一真源在父库 [EvilJoker/foyege-malfoy-theme](https://github.com/EvilJoker/foyege-malfoy-theme) 的 `design/` 与 `assets/`，DSH 适配包（npm `dsh-theme-malfoy`）也在那里。

- 改资产：在父库改 `design/*.json` 或 `assets/wall-*.png` → 跑 `python3 tools/build.py --sync`，会把壁纸同步到本仓库 `preview/wallpapers/` 并重新生成 `tools/design_generated.py`；随后重跑本仓库的 `tools/gen_skin.py` 更新 `skin.v2.css`。
- 本仓库所有脚本运行时只读自带的 `design_generated.py`，**不依赖父库路径**（`/media/vdc` 未挂载也能正常工作）。
- 校验漂移：`python3 tools/build.py --check`（在父库执行）。

**父库（资产真源）路径**
- GitHub：<https://github.com/EvilJoker/foyege-malfoy-theme>
- 本地：`/media/vdc/github/foyege-malfoy-theme`

## 壁纸轮播

皮肤用纯 CSS 在 `.teams-container` 上做 4 张壁纸轮播（无需 JS、无需常驻进程，重启后自动运行）：

- 每张显示 60 秒，4 张一轮共 240 秒；切换处为 2 秒交叉淡入淡出。
- 实现：`::before`（底层）承载偶数帧 1/3，`::after`（顶层）承载奇数帧 2/4 并做透明度淡入淡出；
  图像切换用 `@property` 注册的 `<image>` 自定义属性 `--wb-wall-a` / `--wb-wall-b` 做离散动画。
- 顺序与时长在 `skin.v2.css` 的 `@keyframes wb-wall-b-swap / wb-wall-a-swap / wb-wall-a-fade` 中可调；
  换图只需替换 `preview/wallpapers/wall-1..4.png` 后重跑生成脚本。

- `tools/gen_skin.py` — 皮肤生成脚本：从 WorkBuddy 官方浅色主题 CSS 重映射生成 `packages/workbuddy/skin.v2.css`，并把 `preview/` 下的壁纸与头像复制到 `packages/workbuddy/assets/custom/`
- 右下角作者主页角标：每个站点一行、显示地址，底部附皮肤版本 `v0.1.1` 与「检查更新」按钮，均不烧进壁纸、层级低于内容面板。地址：B站 `space.bilibili.com/1383971575`、YouTube `@Fo_yege1664`、X `x.com/Foyege24`。
  - **静态兜底**（重启后自动生效）：`html::after` 纯 CSS 伪元素，低透明度文本提醒，不可点击。
  - **可点击版**（重启后由守卫自动恢复）：WorkBuddy 皮肤是纯 CSS、无 JS 入口，故由 `tools/apply_credit.py` 经调试端口热替换最新 CSS 并注入真实 DOM `#wb-foyege-credit`——每行是一个 `<a>` 直达对应主页，「检查更新」点击时请求 npm registry 对比 `dsh-theme-malfoy` 最新版本并提示；`html:has(#wb-foyege-credit)::after { content: none }` 自动隐藏静态兜底，避免重复。

## 重启自动恢复（wb-skin-guard.service）

WorkBuddy 启动时读 localStorage 缓存里的官方主题 CSS，不读磁盘槽位 `skin.v2.css`，因此每次重启皮肤与可点击角标都会丢失。已安装 systemd 用户服务 `~/.config/systemd/user/wb-skin-guard.service`（登录自启、崩溃自动重启），由 `tools/wb_skin_guard.py` 常驻轮询：按 WorkBuddy 主进程 `starttime` 识别新实例，在 CDP 主窗口就绪后自动跑一次 `apply_credit.py`；每个实例只应用一次，因此手动 `--rollback` 不会被反复覆盖。

```bash
systemctl --user status wb-skin-guard.service   # 查看守卫状态
journalctl --user -u wb-skin-guard.service      # 查看应用日志
python3 patronus-night/tools/wb_skin_guard.py --status  # 查看当前实例/端口/应用状态
systemctl --user disable --now wb-skin-guard.service    # 停用自动恢复
```

## 热应用可点击角标（无需重启）

```bash
python3 patronus-night/tools/apply_credit.py            # 热替换 CSS + 注入可点击版本/检查更新角标
python3 patronus-night/tools/apply_credit.py --rollback # 移除 DOM 角标，退回静态文本
```

## 重新生成皮肤

```bash
python3 patronus-night/tools/gen_skin.py            # 生成到 packages/workbuddy/
python3 patronus-night/tools/gen_skin.py --out DIR  # 生成到其他目录
```

默认底稿是 WorkBuddy 官方浅色主题「折枝」的槽位 CSS：`~/.workbuddy/appearance-resources/theme-touwj6-1795775832000/skin.v2.css`，可用 `--base-css` 或环境变量 `WB_BASE_THEME_CSS` 指定其他文件。在当前环境重新生成的 `skin.v2.css` 与仓库内提交版本逐字节一致。
