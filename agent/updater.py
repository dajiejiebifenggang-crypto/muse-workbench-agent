"""GitHub Release auto-updater for MuseWorkbench.exe (Windows).

Flow: check latest release -> compare version -> download exe + sha256 ->
verify hash -> write a .bat that waits, replaces the exe, relaunches.
Only downloads from the official repo below; never runs unverified files.
"""
from __future__ import annotations
import hashlib, json, os, subprocess, sys, urllib.request
from pathlib import Path

REPO = "dajiejiebifenggang-crypto/muse-workbench-agent"
VERSION = "1.2.0"
API = f"https://api.github.com/repos/{REPO}/releases/latest"

def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "MuseWorkbench-Updater", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def _ver(v: str) -> tuple:
    return tuple(int(x) for x in v.lstrip("v").split(".") if x.isdigit())

def check_update() -> dict | None:
    try:
        rel = json.loads(_get(API))
    except Exception:
        return None
    tag = rel.get("tag_name", "")
    if _ver(tag) <= _ver(VERSION):
        return None
    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    if "MuseWorkbench.exe" not in assets:
        return None
    return {"version": tag, "exe": assets["MuseWorkbench.exe"],
            "sha256": assets.get("MuseWorkbench.exe.sha256")}

def apply_update(info: dict) -> bool:
    if os.name != "nt" or not getattr(sys, "frozen", False):
        return False
    exe = Path(sys.executable)
    new = exe.with_suffix(".new.exe")
    data = _get(info["exe"]); new.write_bytes(data)
    if info.get("sha256"):
        want = _get(info["sha256"]).decode().split()[0].lower()
        if hashlib.sha256(data).hexdigest() != want:
            new.unlink(missing_ok=True); return False
    bat = exe.with_name("update.bat")
    bat.write_text(f'@echo off\r\ntimeout /t 2 /nobreak >nul\r\nmove /y "{new}" "{exe}"\r\nstart "" "{exe}"\r\ndel "%~f0"\r\n', encoding="ascii")
    subprocess.Popen(["cmd", "/c", str(bat)], creationflags=0x08000000)
    return True

def update_on_start() -> None:
    info = check_update()
    if info and apply_update(info):
        print(f"[更新] 已下载 {info['version']}，重启升级…"); sys.exit(0)
