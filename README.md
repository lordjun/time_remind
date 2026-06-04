# Time Remind

一个 Windows 桌面提示器。启动后立即开始计时，默认 35 分钟后在其他应用之上弹出提醒。

## 运行

首次使用托盘图标前，先安装依赖：

```powershell
& "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\python.exe" -m pip install -r .\requirements.txt
```

如果提示权限不足，可以用“以管理员身份运行”的 PowerShell 执行同一条命令。

```powershell
& "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\python.exe" .\time_remind.py
```

启动后程序在后台计时。到时间后会弹出提醒窗口。安装依赖后，Windows 右下角通知区域会显示 `Time Remind` 图标；鼠标悬停可以看到剩余时间，右键菜单可以打开设置、重置计时或退出。

## 行为

- 默认提醒时间 T 是 35 分钟。
- 点击“我知道了”后，提醒窗口关闭，程序进入 5 分钟后台等待；等待结束后重新开始 T 分钟计时。
- 点击“重置计时”会立刻重新开始当前 T 分钟计时。
- 在设置窗口修改 T 后，当前计时不清零；当已计时时长达到新的 T，就会弹出提醒。
- 如果新的 T 小于当前剩余计时时间，本轮剩余计时时间会改为新的 T。
- 配置保存在 `%APPDATA%\TimeRemind\config.json`。

## 设置

提醒弹窗里点击“设置”可以修改 T。也可以用下面命令直接打开设置窗口：

```powershell
& "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\python.exe" .\time_remind.py --settings
```

## 开机自动启动

如果直接运行 `.\install_startup.ps1` 出现 “running scripts is disabled on this system”，这是 PowerShell 执行策略阻止脚本运行。用下面任一方式安装。

方式一：双击或运行批处理包装器：

```cmd
install_startup.bat
```

方式二：在 PowerShell 里临时绕过当前脚本的执行策略：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install_startup.ps1
```

取消开机启动：

```cmd
uninstall_startup.bat
```

或：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\uninstall_startup.ps1
```
