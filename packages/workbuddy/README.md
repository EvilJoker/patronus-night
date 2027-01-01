# WorkBuddy 皮肤包 · 守护神·夜幕

通过 npm 包 [`patronus-night`](https://www.npmjs.com/package/patronus-night) 分发：安装只需在终端运行 `npx patronus-night`。

安装方法、效果预览与常见问题见仓库根目录的 [README](../../README.md)。

这里放的是 WorkBuddy 桌面端皮肤本体：

| 文件 | 说明 |
|---|---|
| `skin.v2.css` | 皮肤样式（相对资源路径）：全量 `--wb-* / --cb-* / --cr-* / --vscode-*` token 暗色重映射 + 首页壁纸 + 侧栏毛玻璃 + 输入区玻璃 + 暖金聚焦态 + 作者角标 |
| `assets/custom/wall-1.png` ~ `wall-4.png` | 轮播壁纸（3840×2158，1 守护、2 马尔芙特写、3 跳舞、4 奔跑） |
| `assets/custom/patronus-avatar.jpg` | 守护神头像（助手形象槽位） |
| `install.mjs` | 跨平台安装器（npm 包 `patronus-night` 的 CLI）：写入槽位 + 热应用 + 启动缓存 + 可点击角标，支持 `--restore` |
| `install.sh` / `uninstall.sh` | 早期 Linux 槽位写入 / 清理脚本（仅写文件，不含热应用） |
| `dist/patronus-night-workbuddy.zip` | 可移植包（相对路径版，留档） |

外观列表里的名称沿用官方免费主题「庄周捕蝶」，这是 WorkBuddy 的限制，原因见根 README 的安装说明。

## 配色

- 底：`#0B131A`（夜幕）/ `#0D1820`（inset）/ `#101C26`（卡片）/ `#12202B` / `#162531`（面板）
- 主色（月光银蓝）：`#9FC3DE`（链接、品牌、图标）
- 焦点（灯笼暖金）：`#F0A868`（发送键、选中条、待确认徽标；hover `#FFBC85`，深色字 `#1A0F06`）
- 文字：`#EAF2F8` / `#B9CAD8` / `#8DA2B3`
- 语义：错误 `#FF6B61`，成功 `#7FC79A`
