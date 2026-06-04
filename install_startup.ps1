$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\pythonw.exe"
if (-not (Test-Path -LiteralPath $python)) {
    $python = "C:\Users\Lordjun\AppData\Local\Programs\Python\Python312\python.exe"
}

$launcher = Join-Path $projectRoot "time_remind.py"
if (-not (Test-Path -LiteralPath $launcher)) {
    throw "Cannot find launcher: $launcher"
}

$startupDir = [Environment]::GetFolderPath("Startup")
$shortcutPath = Join-Path $startupDir "Time Remind.lnk"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $python
$shortcut.Arguments = "`"$launcher`""
$shortcut.WorkingDirectory = $projectRoot
$shortcut.WindowStyle = 7
$shortcut.Description = "Start Time Remind at Windows sign-in"
$shortcut.Save()

Write-Host "Installed startup shortcut: $shortcutPath"
