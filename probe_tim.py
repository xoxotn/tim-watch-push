"""
TIM 窗口探测器
作用：确认 TIM 窗口能不能被 Windows UI 自动化识别，顺便把控件树打出来。
用法：
    pip install uiautomation
    python probe_tim.py > tim_tree.txt
然后把 tim_tree.txt 发回给我。
"""

import sys

import uiautomation as auto

MAX_DEPTH = 8


def find_tim_window():
    """返回标题里带 TIM 的顶层窗口。"""
    root = auto.GetRootControl()
    candidates = []
    for w in root.GetChildren():
        try:
            name = w.Name or ""
            cls = w.ClassName or ""
        except Exception:
            continue
        if "TIM" in name.upper() or "TIM" in cls.upper():
            candidates.append(w)
    if not candidates:
        return None
    print("== 候选窗口 ==")
    for i, w in enumerate(candidates):
        print(f"  [{i}] title={w.Name!r} class={w.ClassName!r}")
    # 取面积最大的那个，通常是主窗口
    candidates.sort(
        key=lambda w: (w.BoundingRectangle.right - w.BoundingRectangle.left)
        * (w.BoundingRectangle.bottom - w.BoundingRectangle.top),
        reverse=True,
    )
    return candidates[0]


def dump(ctrl, depth=0):
    if depth > MAX_DEPTH:
        return
    try:
        name = ctrl.Name
    except Exception:
        name = "<no-name>"
    try:
        ctype = ctrl.ControlTypeName
    except Exception:
        ctype = "?"
    try:
        cls = ctrl.ClassName
    except Exception:
        cls = "?"
    try:
        r = ctrl.BoundingRectangle
        rect = f"({r.left},{r.top},{r.right - r.left}x{r.bottom - r.top})"
    except Exception:
        rect = "?"
    print("  " * depth + f"[{ctype}] name={name!r} class={cls!r} rect={rect}")
    try:
        children = ctrl.GetChildren()
    except Exception:
        children = []
    for c in children:
        dump(c, depth + 1)


def main():
    win = find_tim_window()
    if win is None:
        print("没有找到 TIM 窗口。请先打开 TIM 并保持登录，再运行本脚本。")
        sys.exit(1)
    print(f"\n== 选中窗口 ==\n title={win.Name!r} class={win.ClassName!r}")
    print(f" rect={win.BoundingRectangle}")
    print("\n== 控件树 ==")
    dump(win)


if __name__ == "__main__":
    main()
