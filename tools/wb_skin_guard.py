#!/usr/bin/env python3
"""WorkBuddy 守护神·夜幕皮肤自动重应用守卫（常驻轮询）。

背景：WorkBuddy 桌面端启动时读 localStorage 缓存里的官方「庄周捕蝶」CSS，
不读磁盘槽位 skin.v2.css，因此每次重启皮肤都会打回官方浅色；可点击角标
（DOM）重启后也必然丢失。apply_credit.py 能热恢复两者，但需要手动触发。

本守卫常驻后台，检测 WorkBuddy 主进程的新实例（按 /proc/<pid>/stat 的
starttime 识别，重启会变），在 CDP 与 file: 主窗口就绪后自动跑一次
apply_credit.py。每个实例只应用一次，因此用户主动 --rollback 后不会被
反复覆盖；只有真正重启 WorkBuddy 才重新应用。

用法：
  python3 tools/wb_skin_guard.py           # 常驻轮询（默认每 8 秒）
  python3 tools/wb_skin_guard.py --once    # 检查一次，若新实例则应用后退出
  python3 tools/wb_skin_guard.py --status  # 打印当前状态后退出
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
APPLY = os.path.join(HERE, "apply_credit.py")
STATE = os.path.expanduser("~/.config/wb-skin-guard/state.json")
CDP_PORTS = (9333, 9230)  # 与 apply_credit.py 保持一致
READY_WAIT = 180          # 新实例最长等待 CDP 就绪秒数
POLL = 8


def log(msg):
    print(f"[wb-skin-guard {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def workbuddy_instance():
    """返回当前 WorkBuddy 主进程的 (starttime, pid)，找不到返回 (None, None)。

    主进程命令行特征：/tmp/.mount_workbu*/workbuddy --no-sandbox ... --remote-debugging-port=
    用 argv[0] 精确匹配，避免误命中含同样字符串的 bash -c 包装进程。
    """
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            argv = open(f"/proc/{pid}/cmdline", "rb").read().split(b"\x00")
            if not argv:
                continue
            exe = os.path.basename(argv[0].decode("utf-8", "ignore"))
            cmd = " ".join(a.decode("utf-8", "ignore") for a in argv if a)
            if exe == "workbuddy" and "--no-sandbox" in cmd and "--remote-debugging-port=" in cmd:
                stat = open(f"/proc/{pid}/stat", encoding="utf-8").read()
                starttime = stat.rsplit(")", 1)[1].split()[19]  # 字段 22（starttime）
                return starttime, int(pid)
        except (OSError, IndexError, ValueError):
            continue
    return None, None


def cdp_ready():
    """探测 WorkBuddy 的 CDP 是否已就绪且有 file: 主窗口。"""
    for port in CDP_PORTS:
        try:
            ver = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2))
            if "WorkBuddy" not in ver.get("User-Agent", ""):
                continue
            pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2))
            if any(x.get("type") == "page" and x.get("url", "").startswith("file:") for x in pages):
                return port
        except Exception:
            continue
    return None


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def save_state(starttime, pid):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({"starttime": starttime, "pid": pid, "applied_at": time.strftime("%Y-%m-%d %H:%M:%S")}, f, ensure_ascii=False, indent=2)


def apply_once(starttime, pid):
    """等待 CDP 就绪并跑一次 apply_credit.py，成功写入 state 返回 True。"""
    deadline = time.time() + READY_WAIT
    while time.time() < deadline:
        port = cdp_ready()
        if port:
            r = subprocess.run([sys.executable, APPLY], capture_output=True, text=True)
            if r.returncode == 0 and "DOM 角标:" in r.stdout and "ok:" in r.stdout:
                save_state(starttime, pid)
                log(f"已应用到 WorkBuddy 实例 starttime={starttime} pid={pid} port={port}")
                log("  " + r.stdout.strip().replace("\n", " | "))
                return True
            log(f"应用未完成（port={port}），稍后重试：{(r.stderr or r.stdout).strip()[:160]}")
        time.sleep(3)
    log(f"等待 {READY_WAIT}s 仍未就绪，本轮放弃；下轮继续尝试")
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="只检查一次")
    ap.add_argument("--status", action="store_true", help="打印状态后退出")
    args = ap.parse_args()

    if args.status:
        st, pid = workbuddy_instance()
        print(json.dumps({"current": {"starttime": st, "pid": pid}, "cdp_port": cdp_ready(),
                          "state": load_state()}, ensure_ascii=False, indent=2))
        return

    if args.once:
        st, pid = workbuddy_instance()
        state = load_state()
        if st is None:
            log("未发现 WorkBuddy 主进程")
        elif state.get("starttime") == str(st):
            log(f"实例 starttime={st} 已应用过，跳过（如需重应用请直接运行 apply_credit.py）")
        else:
            apply_once(str(st), pid)
        return

    log(f"守卫启动，轮询间隔 {POLL}s，state={STATE}")
    while True:
        try:
            st, pid = workbuddy_instance()
            state = load_state()
            if st is not None and state.get("starttime") != str(st):
                log(f"检测到新 WorkBuddy 实例 starttime={st} pid={pid}，准备应用…")
                apply_once(str(st), pid)
        except Exception as e:
            log(f"轮询异常：{e}")
        time.sleep(POLL)


if __name__ == "__main__":
    main()
