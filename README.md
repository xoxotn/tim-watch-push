# TIM 群消息 → 手表

把 Windows 上 TIM 的群消息，通过 Bark 推到 iPhone，再由通知镜像出现在 Apple Watch 上。

## 整体链路

```
TIM（Windows，常开）
   ↓ UI 自动化，每 2 秒扫一次窗口文字
tim_push.py
   ↓ HTTP POST
Bark
   ↓
iPhone 通知
   ↓ 镜像
Apple Watch
```

## 准备

1. **iPhone 装 Bark**（App Store 搜 Bark），打开后复制你的推送地址，形如
   `https://api.day.app/xxxxxxxx`
2. **Windows 装 Python 3.10+**，安装时勾选 *Add Python to PATH*
3. 下载本仓库两个文件：`probe_tim.py`、`tim_push.py`

## 装依赖

在文件所在目录打开 PowerShell：

```powershell
pip install uiautomation requests
```

## 第一步：先测推送通道

```powershell
python tim_push.py --bark https://api.day.app/你的KEY --test
```

手表收到通知，说明通道通了。

## 第二步：探测 TIM 窗口结构

打开 TIM，停在你关心的那个群聊窗口，然后：

```powershell
python probe_tim.py > tim_tree.txt
```

把 `tim_tree.txt` 的内容发给我，我按你的 TIM 版本调精确的匹配规则。

## 第三步：正式监听

```powershell
python tim_push.py --bark https://api.day.app/你的KEY --title 群名关键词
```

- `--title` 填 TIM 窗口标题里的关键词，留空则盯主窗口
- 第一次运行只记录现有内容，不推送
- 之后出现新文字就推一条

## 注意

- 这个版本是**文字优先**的通用方案，图片暂时只会有占位
- 不同 TIM 版本暴露的控件不同，如果一条都推不出来，就是 `probe_tim.py` 那步要调
- 想后台常驻，把命令写成 `.bat`，用 `pythonw` 启动，避免留一个黑窗口
- 群消息量大时通知会刷屏，后面可以加关键词过滤和白名单
