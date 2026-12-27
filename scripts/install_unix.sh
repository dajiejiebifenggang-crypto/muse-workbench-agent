#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
echo "装好。先模拟模式：python3 -m agent.server --dry-run"
echo "正式控制：    python3 -m agent.server"
echo "然后浏览器打开 http://127.0.0.1:8765/"
echo "macOS 还需给终端开：系统设置 > 隐私与安全性 > 辅助功能 + 屏幕录制"
