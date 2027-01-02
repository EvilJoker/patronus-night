# 守护神·夜幕 · WorkBuddy 皮肤

[![npm](https://img.shields.io/badge/npm-patronus--night-F7BE82)](https://www.npmjs.com/package/patronus-night)

![守护神·夜幕预览](https://raw.githubusercontent.com/EvilJoker/patronus-night/main/preview/cover.png)

给 WorkBuddy 桌面端的一套夜幕色皮肤：四张 4K 壁纸轮播，月光银蓝配一点灯笼暖金。

## 特性

- **四张 4K 壁纸，每分钟换一张**：纯 CSS 轮播，不用常驻后台，也不影响界面流畅。
- **从外到内一套夜幕**：深蓝底、月光银蓝的文字与图标，发送键和选中态用灯笼暖金点亮；侧栏、输入区、卡片是同色系玻璃质感，长时间盯着不刺眼。
- **低调的作者角标**：右下角淡淡一行，B站 / YouTube / X / GitHub 点了直达；喜欢的话，按那颗 ♥ 去 GitHub 点个 Star。还能顺手检查更新。
- **中英文可选**：角标底部「中文 / EN」一键切换，默认跟随系统语言；选过之后会记住，英文界面也能用。
- **不碰 WorkBuddy 安装目录**：只占用一个官方主题的本地缓存槽位，随时一键还原。

## 安装

**需要**：WorkBuddy 桌面端、[Node.js](https://nodejs.org/) 22 或更新版本（Windows / macOS / Linux 通用）。

1. 打开 WorkBuddy → **设置 → 外观**，点一下「**庄周捕蝶**」，让它把主题下载到本地。
2. 在终端执行：

   ```sh
   npx patronus-night
   ```

   第一次运行会从 npm 下载并自动安装，不需要先克隆仓库。

3. 完成。皮肤立即生效，重启 WorkBuddy 后也会保留。

也可以先 `npm i -g patronus-night`，之后直接运行 `patronus-night`。

> **为什么要点「庄周捕蝶」？** WorkBuddy 的外观列表只认官方主题，没有自定义皮肤导入入口。本皮肤借用了官方免费主题「庄周捕蝶」的本地槽位，所以外观列表里的名字和封面仍显示「庄周捕蝶」，实际看到的是「守护神·夜幕」。

### 还原官方外观

```sh
npx patronus-night --restore
```

保持 WorkBuddy 打开时运行，界面会立刻切回官方主题；重启后也一样。

## 常见问题

- **外观列表里显示的还是「庄周捕蝶」？** 正常，受 WorkBuddy 限制，槽位名称沿用官方主题，内容已经是「守护神·夜幕」。
- **安装完没有变化？** 确认第 1 步点过「庄周捕蝶」，并且运行命令时 WorkBuddy 是打开的；或者重启一次 WorkBuddy。
- **WorkBuddy 更新后皮肤没了？** 重新执行一遍安装命令即可。
- **能换壁纸吗？** 可以，替换 `preview/wallpapers/` 下四张同尺寸 PNG 后重跑生成脚本，见 [docs/DEVELOPING.md](docs/DEVELOPING.md)。
- **安全吗？** 不改 WorkBuddy 的应用文件，不联网上报，也不会收集任何数据；安装脚本只读写 `~/.workbuddy/` 下的主题缓存目录。

## 其他平台

用 DeepSeek Harness（DSH）？同款主题以插件形式提供：[EvilJoker/foyege-malfoy-theme](https://github.com/EvilJoker/foyege-malfoy-theme)。

## 支持 FOYEGE

完全免费、MIT 开源。做这个皮肤纯粹是出于对 FOYEGE 的马尔福的喜爱，所以也把 FOYEGE 的主页链接内置在了角标里。喜欢就点个 Star，或者分享给朋友；有问题、有需求、有想法，欢迎在 [Issues](https://github.com/EvilJoker/patronus-night/issues) 里留言，后续会持续把更多 FOYEGE 马尔福的照片更新进主题里。

作者主页：[B站](https://space.bilibili.com/1383971575) · [YouTube](https://www.youtube.com/@Fo_yege1664) · [X](https://x.com/Foyege24)

## 声明与 License

非官方粉丝作品，与 Warner Bros.、Tencent 均无关联；《哈利·波特》及其角色、世界观的相关权利归其权利人所有。壁纸为同人创作素材，随皮肤免费使用，请勿单独转售。

代码以 [MIT](LICENSE) 授权。
