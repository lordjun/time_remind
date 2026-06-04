# Time Remind

一个 Windows 桌面提示器。启动后立即开始计时，默认 35 分钟后在其他应用之上弹出提醒。

## 运行

```powershell
& "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\python.exe" .\time_remind.py
```

启动后程序在后台计时。到时间后会弹出提醒窗口。

## 行为

- 默认提醒时间 T 是 35 分钟。
- 点击“我知道了”后，提醒窗口关闭，程序进入 5 分钟后台等待；等待结束后重新开始 T 分钟计时。
- 点击“重置计时”会立刻重新开始当前 T 分钟计时。
- 在设置窗口修改 T 后，当前计时不清零；当已计时时长达到新的 T，就会弹出提醒。
- 配置保存在 `%APPDATA%\TimeRemind\config.json`。

## 设置

提醒弹窗里点击“设置”可以修改 T。也可以用下面命令直接打开设置窗口：

```powershell
& "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\python.exe" .\time_remind.py --settings
```

## 开机自动启动

安装开机启动：

```powershell
.\install_startup.ps1
```

取消开机启动：

```powershell
.\uninstall_startup.ps1
```
