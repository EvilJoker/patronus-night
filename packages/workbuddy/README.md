# WorkBuddy 包 · 守护神·夜幕（patronus-night）

方案 A（沉浸全屏）的 WorkBuddy 桌面端皮肤，壁纸为 4 张 3840×2158 无水印 PNG 的纯 CSS 轮播（每 60 秒切换一张，2 秒交叉淡入淡出）。

> **推荐用仓库的主题选择器应用（纯路径替换，重启生效）**：
> ```bash
> cd themes && ./theme ui                    # Web 面板：选主题 → 应用
> cd themes && ./theme apply patronus-night # 命令行写入替换路径
> cd themes && ./theme restore              # 清理槽位
> ```
> 详见 `themes/selector/README.md`。

## 文件

| 文件 | 说明 |
|---|---|
| `skin.v2.css` | 皮肤样式（相对资源路径）：全量 `--wb-* / --cb-* / --cr-* / --vscode-*` token 暗色重映射 + 首页壁纸 + 侧栏毛玻璃 + 输入区玻璃 + 暖金聚焦态 |
| `assets/custom/wall-1.png` ~ `wall-4.png` | 轮播壁纸（3840×2158，逐字节复制自原图，未压缩）：1 守护-AI超分、2 马尔芙特写、3 跳舞跳舞、4 奔跑 |
| `assets/custom/patronus-avatar.jpg` | 守护神头像（助手形象槽位） |
| `install.sh` / `uninstall.sh` | 独立槽位写入 / 清理脚本 |
| `dist/patronus-night-workbuddy.zip` | 可移植包（相对路径版；留档） |

## 配色

- 底：`#0B131A`（夜幕）/ `#0D1820`（inset）/ `#101C26`（卡片）/ `#12202B` / `#162531`（面板）
- 主色（月光银蓝）：`#9FC3DE`（链接、品牌、图标）
- 焦点（灯笼暖金）：`#F0A868`（发送键、选中条、待确认徽标；hover `#FFBC85`，深色字 `#1A0F06`）
- 文字：`#EAF2F8` / `#B9CAD8` / `#8DA2B3`
- 语义：错误 `#FF6B61`，成功 `#7FC79A`

## 安装（槽位法，无需调试端口）

```bash
cd themes && ./theme apply patronus-night   # 推荐：写入 selector/config.json 配置的路径
# 或者独立脚本：
cd themes/patronus-night/packages/workbuddy && ./install.sh
```

写入完成后**重启 WorkBuddy** 即加载新皮肤（无需探测进程、无需更新缓存）。

- 原理：桌面端主题列表只来自官方目录；但选中的主题启动时会读
  `~/.workbuddy/appearance-resources/<resourceKey>-<updatedAt>/skin.v2.css` 本地路径。
  本皮肤占用官方免费主题「庄周捕蝶」（`theme-tpnzvm-1798192025000`），把
  `skin.v2.css` 里的 `./assets/` 改写成 `local-file://` 绝对地址后写入。
- 前提：WorkBuddy「设置 → 外观」当前已选中「庄周捕蝶」（已持久化）。
- 只新增/替换一个目录，**不改任何已有主题 / 启动项 / 应用文件**。
- 限制：外观列表里的名称和封面仍是官方「庄周捕蝶」；皮肤内容是我们的「守护神·夜幕」。

## 清理

`./theme restore`（或 `./uninstall.sh`）只删除带标记的槽位目录；重启 WorkBuddy 或在设置里切回「深色」恢复官方外观。
