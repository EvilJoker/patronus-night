#!/usr/bin/env python3
"""热应用 WorkBuddy 守护神·夜幕皮肤 + 可点击作者主页角标（无需重启）。

原理：WorkBuddy 桌面端把皮肤 CSS 放进 document.adoptedStyleSheets[0]，且皮肤
系统只有 CSS、没有 JS 注入入口。因此：
  1. 读生效槽位的最新 skin.v2.css，用 new CSSStyleSheet().replaceSync() 热替换
     adoptedStyleSheets[0]（壁纸、标题栏、角标样式一并更新）；
  2. 皮肤 CSS 的 html::after 是每站点一行的静态兜底文本（不可点击）；本脚本再
     注入一个真实 DOM #wb-foyege-credit，每行一个 <a> 直达对应主页，CSS 里的
     html:has(#wb-foyege-credit)::after { content: none } 会自动隐藏兜底文本。

幂等：重复运行只会替换/重建角标，不会叠加。--rollback 可移除注入的 DOM，
     退回纯 CSS 静态文本角标。

用法：
  python3 tools/apply_credit.py            # 热替换 CSS + 注入可点击角标
  python3 tools/apply_credit.py --rollback # 移除 DOM 角标，恢复静态文本
"""
import argparse
import json
import os
import sys
import urllib.request

import websocket

from design_generated import (
    CREDIT_TITLE, PKG, REGISTRY_LATEST, PKG_URL, RELEASES_URL, SOCIALS, GITHUB, VERSION,
)

CDP_PORTS = (9333, 9230)  # 9333 为改端口后的目标；9230 兼容尚未换端口的旧启动实例


def detect_cdp():
    """探测当前 WorkBuddy 主窗口的 CDP /json/list 地址（按 User-Agent 校验归属）。"""
    for port in CDP_PORTS:
        try:
            ver = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2))
            if "WorkBuddy" in ver.get("User-Agent", ""):
                return f"http://127.0.0.1:{port}/json/list"
        except Exception:
            continue
    sys.exit("未找到 WorkBuddy 的 CDP 端口（已试 9333 / 9230）")
def find_slot_css():
    """定位已安装本皮肤的主题槽位 CSS（~/.workbuddy/appearance-resources/theme-tpnzvm-*/skin.v2.css）。"""
    res = os.path.expanduser("~/.workbuddy/appearance-resources")
    names = sorted(os.listdir(res)) if os.path.isdir(res) else []
    slots = [n for n in names if n.startswith("theme-tpnzvm-")]
    ours = [n for n in slots if os.path.exists(os.path.join(res, n, ".patronus-night"))]
    for name in ours + slots:
        path = os.path.join(res, name, "skin.v2.css")
        if os.path.exists(path) and "patronus-night" in open(path, encoding="utf-8").read():
            return path
    sys.exit("未找到已安装的 patronus-night 槽位（先运行 packages/workbuddy/install.mjs 或 install.sh）")


BADGE_ID = "wb-foyege-credit"
# VERSION / PKG / REGISTRY_LATEST / PKG_URL / RELEASES_URL / SOCIALS / CREDIT_TITLE
# 均来自 design_generated.py（由父库 design/brand.json 同步生成，勿在此硬编码）。


def build_dom():
    rows = "".join(
        f'<a class="wb-credit-row" href="{href}" target="_blank" rel="noopener noreferrer" title="{title}">'
        f'<span class="wb-credit-site">{label}</span>'
        f'<span class="wb-credit-url">{url}</span></a>'
        for label, url, href, title in SOCIALS
    )
    # GitHub 仓库入口 + 引导点 Star 的心形按钮（同 href，一点打开仓库页）
    gh_row = (
        f'<a class="wb-credit-row" href="{GITHUB["href"]}" target="_blank" rel="noopener noreferrer" title="{GITHUB["title"]}">'
        f'<span class="wb-credit-site">{GITHUB["label"]}</span>'
        f'<span class="wb-credit-url">{GITHUB["url"]}</span></a>'
    )
    star = (
        f'<a class="wb-credit-star" href="{GITHUB["href"]}" target="_blank" rel="noopener noreferrer" title="{GITHUB["starTitle"]}">'
        f'<span class="wb-credit-heart" aria-hidden="true">♥</span>'
        f'<span class="wb-credit-star-text">{GITHUB["starText"]}</span></a>'
    )
    return (
        f'<div id="{BADGE_ID}" data-plugin="patronus-night">'
        f'<div class="wb-credit-title">{CREDIT_TITLE}</div>{rows}{gh_row}{star}'
        f'<div class="wb-credit-foot">'
        f'<span class="wb-credit-ver">v{VERSION}</span>'
        f'<button type="button" class="wb-credit-check" data-wb-check title="检查 npm 上的最新版本">检查更新</button>'
        f'</div>'
        f'<div class="wb-credit-status" aria-live="polite" hidden></div>'
        f'</div>'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rollback", action="store_true", help="移除 DOM 角标，退回静态文本")
    args = ap.parse_args()

    pages = json.load(urllib.request.urlopen(detect_cdp(), timeout=10))
    page = next((x for x in pages if x.get("type") == "page" and x.get("url", "").startswith("file:")), None)
    if not page:
        sys.exit("未找到 WorkBuddy 主窗口（file: 页面）")
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=20, suppress_origin=True)

    def ev(expr, req_id):
        ws.send(json.dumps({"id": req_id, "method": "Runtime.evaluate", "params": {
            "expression": expr, "returnByValue": True, "awaitPromise": True}}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == req_id:
                return m.get("result", {})

    if not args.rollback:
        css = open(find_slot_css(), encoding="utf-8").read()
        assert CREDIT_TITLE in css and "#wb-foyege-credit" in css, "槽位 CSS 不是最新版，请先运行 gen_skin.py + install.sh"
        # 1) 热替换 adoptedStyleSheets[0]
        r1 = ev("(function(){var a=document.adoptedStyleSheets||[];if(!a.length)return 'no-sheet';"
                "var s=new CSSStyleSheet();s.replaceSync(" + json.dumps(css, ensure_ascii=False) +
                ");var n=Array.from(a);n[0]=s;document.adoptedStyleSheets=n;return 'ok:'+s.cssRules.length})()", 1)
        print("CSS 热替换:", r1.get("result", {}).get("value"))
        # 2) 注入/重建可点击 DOM 角标
        r2 = ev("(function(){document.getElementById(" + json.dumps(BADGE_ID) + ")?.remove();"
                "var d=document.createElement('div');d.innerHTML=" + json.dumps(build_dom(), ensure_ascii=False) +
                ";var el=d.firstElementChild;document.body.append(el);"
                "window.__wbCreditCheck=async function(btn){"
                "var status=el.querySelector('.wb-credit-status');"
                "btn.disabled=true;status.hidden=false;status.textContent='检查中…';"
                "try{var r=await fetch(" + json.dumps(REGISTRY_LATEST) + ",{cache:'no-store'});"
                "if(!r.ok)throw new Error('HTTP '+r.status);var data=await r.json();"
                "var latest=String(data.version||'');"
                "function cmp(a,b){var pa=a.split('.').map(function(n){return parseInt(n,10)||0}),"
                "pb=b.split('.').map(function(n){return parseInt(n,10)||0});"
                "for(var i=0;i<Math.max(pa.length,pb.length);i++){var d=(pa[i]||0)-(pb[i]||0);if(d)return d}return 0}"
                "if(cmp(latest," + json.dumps(VERSION) + ")>0){status.innerHTML='发现新版本 v'+latest+' · "
                "<a href=" + json.dumps(PKG_URL) + " target=_blank rel=\"noopener noreferrer\">前往更新</a>'}"
                "else{status.textContent='已是最新版本'}"
                "}catch(e){status.innerHTML='检查失败 · <a href=" + json.dumps(RELEASES_URL) +
                " target=_blank rel=\"noopener noreferrer\">查看发布页</a>'}"
                "finally{btn.disabled=false}};"
                "el.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-wb-check]');"
                "if(b)window.__wbCreditCheck(b)});"
                "return JSON.stringify({id:el.id,links:el.querySelectorAll('a').length,"
                "ver:el.querySelector('.wb-credit-ver').textContent,"
                "check:!!el.querySelector('[data-wb-check]'),"
                "first:el.querySelector('a').getAttribute('href'),"
                "after:getComputedStyle(document.documentElement,'::after').content})})()", 2)
        print("DOM 角标:", r2.get("result", {}).get("value"))
    else:
        r = ev("(function(){document.getElementById(" + json.dumps(BADGE_ID) + ")?.remove();"
               "return JSON.stringify({dom:!!document.getElementById(" + json.dumps(BADGE_ID) + "),"
               "after:getComputedStyle(document.documentElement,'::after').content.slice(0,40)})})()", 1)
        print("回滚:", r.get("result", {}).get("value"))

    ws.close()


if __name__ == "__main__":
    main()
