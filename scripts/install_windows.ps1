# 在自己电脑运行：安装依赖（需要已装 Python 3.10+，python.org 官方版）
$ErrorActionPreference = "Stop"
python -m pip install --upgrade pip
python -m pip install -r "$PSScriptRoot\..\requirements.txt"
Write-Host "装好。先模拟模式：python -m agent.server --dry-run"
Write-Host "正式控制：    python -m agent.server"
Write-Host "然后浏览器打开 http://127.0.0.1:8765/"
