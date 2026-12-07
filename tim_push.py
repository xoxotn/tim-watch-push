"""
TIM 群消息 -> Bark -> iPhone -> Apple Watch

用法：
    pip install uiautomation requests
    python tim_push.py --bark https://api.day.app/你的KEY --title TIM群

    # 只先测 Bark 通不通
    python tim_push.py --bark https://api.day.app/你的KEY --test

说明：
    脚本会盯着标题里包含 --title 的 TIM 聊天窗口（不包含就盯 TIM 主窗口），
    每 SECONDS 秒扫一次窗口里的文字控件，出现新文字就推一条通知。
    第一次运行只记录已有内容，不推送，避免刷屏。
"""

import argparse
import re
import sys
import time
from datetime import datetime

import requests
import uiautomation as auto

SECONDS = 2.0
MAX_DEPTH = 8

# 忽略这类文字：时间戳、纯数字、太短的
IGNORE_RE = re.compile(r"^(\d{1,2}:\d{2}(:\d{2})?|\d+|\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)$")


def find_window(title_keyword):
    root = auto.GetRootControl()
    best = None
    best_area = 0
    for w in root.GetChildren():
        try:
            name = w.Name or ""
        except Exception:
            continue
        if "TIM" not in name.upper():
            continue
        if title_keyword and title_keyword not in name:
            continue
        try:
            r = w.BoundingRectangle
            area = (r.right - r.left) * (r.bottom - r.top)
        except Exception:
            area = 0
        if area > best_area:
            best, best_area = w, area
    return best


def collect_texts(ctrl, out, depth=0):
    if depth > MAX_DEPTH:
        return
    try:
        name = (ctrl.Name or "").strip()
        ctype = ctrl.ControlTypeName
    except Exception:
        return
    if name and ctype in ("TextControl", "DocumentControl", "EditControl"):
        if len(name) >= 2 and not IGNORE_RE.match(name):
            out.append(name)
    try:
        children = ctrl.GetChildren()
    except Exception:
        children = []
    for c in children:
        collect_texts(c, out, depth + 1)


def bark(url, title, body):
    payload = {"title": title, "body": body, "group": "TIM"}
    try:
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        print(f"[warn] 推送失败: {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bark", required=True, help="Bark 推送地址")
    ap.add_argument("--title", default="", help="TIM 聊天窗口标题关键词，留空则盯主窗口")
    ap.add_argument("--test", action="store_true", help="只发一条测试推送")
    args = ap.parse_args()

    if args.test:
        bark(args.bark, "TIM 测试", f"推送通道正常 {datetime.now():%H:%M:%S}")
        print("已发送测试推送，看一眼手表有没有收到。")
        return

    win = find_window(args.title)
    if win is None:
        print("没找到匹配的 TIM 窗口，先确认 TIM 已登录，且窗口标题包含：", args.title)
        sys.exit(1)

    print(f"开始监听：{win.Name!r}，每 {SECONDS} 秒扫描一次，Ctrl+C 退出。")

    seen = set()
    first_round = True
    while True:
        texts = []
        collect_texts(win, texts)
        new_items = []
        for t in texts:
            if t not in seen:
                seen.add(t)
                new_items.append(t)
        # 防止内存无限增长
        if len(seen) > 5000:
            seen = set(list(seen)[-2000:])

        if first_round:
            first_round = False
            print(f"已记录 {len(new_items)} 条现有文字，不推送。")
        elif new_items:
            body = "\n".join(new_items)[:400]
            bark(args.bark, "TIM 新消息", body)
            print(f"[{datetime.now():%H:%M:%S}] 推送 {len(new_items)} 条")

        # 窗口没了就等它回来
        if not win.Exists(0.1):
            print("窗口不存在，等待中…")
            while True:
                time.sleep(3)
                win = find_window(args.title)
                if win is not None:
                    print("窗口回来了，继续。")
                    break

        time.sleep(SECONDS)


if __name__ == "__main__":
    main()
