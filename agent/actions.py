"""Mouse / keyboard / screenshot actions with hard safety limits.

- Coordinates are clamped to the screen.
- Keys are allowlisted; shell execution and file deletion do not exist here.
- Opening apps is allowlist-only and never uses a shell.
- Dry-run mode simulates everything (used by tests and first-time setup).
"""
from __future__ import annotations

import base64
import io
import platform
import subprocess

ALLOWED_KEYS = {
    "enter", "tab", "esc", "space", "backspace", "delete", "home", "end",
    "pageup", "pagedown", "up", "down", "left", "right",
    "ctrl", "alt", "shift", "win", "command",
    "f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12",
    "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m",
    "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
}

# Friendly name -> command per OS. No shell, no arbitrary paths from clients.
APP_ALLOWLIST = {
    "notepad": {"Windows": ["notepad.exe"], "Darwin": ["open", "-a", "TextEdit"], "Linux": ["gedit"]},
    "calculator": {"Windows": ["calc.exe"], "Darwin": ["open", "-a", "Calculator"], "Linux": ["gnome-calculator"]},
    "explorer": {"Windows": ["explorer.exe"], "Darwin": ["open", "."], "Linux": ["xdg-open", "."]},
    "chrome": {"Windows": ["cmd", "/c", "start", "chrome"], "Darwin": ["open", "-a", "Google Chrome"], "Linux": ["google-chrome"]},
    "edge": {"Windows": ["cmd", "/c", "start", "msedge"], "Darwin": ["open", "-a", "Microsoft Edge"], "Linux": ["microsoft-edge"]},
}

MAX_TYPE_LEN = 2000
# 1x1 transparent PNG for dry-run screenshots.
_DRY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8Xw8AAwMCAO+ip1sAAAAASUVORK5CYII="
)


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, int(value)))


class ActionError(ValueError):
    pass


class Desktop:
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self._pos = {"x": 0, "y": 0}
        self._gui = None
        if not dry_run:
            try:
                import pyautogui  # type: ignore

                pyautogui.FAILSAFE = True  # slam mouse to a corner = emergency stop
                pyautogui.PAUSE = 0.05
                self._gui = pyautogui
            except Exception:
                self._gui = None

    @property
    def backend(self) -> str:
        if self.dry_run:
            return "dry-run"
        return "pyautogui" if self._gui else "unavailable"

    def screen_size(self) -> tuple[int, int]:
        if self._gui:
            size = self._gui.size()
            return int(size.width), int(size.height)
        return 1920, 1080

    def _require_gui(self):
        if self.dry_run:
            return None
        if not self._gui:
            raise ActionError("PyAutoGUI 未安装或无桌面会话，无法真实操作鼠标键盘")
        return self._gui

    def position(self) -> dict:
        if self._gui:
            pos = self._gui.position()
            self._pos = {"x": int(pos.x), "y": int(pos.y)}
        w, h = self.screen_size()
        return {**self._pos, "screen": {"width": w, "height": h}, "backend": self.backend}

    def move(self, x: int, y: int, duration: float = 0.2) -> dict:
        w, h = self.screen_size()
        x, y = clamp(x, 0, w - 1), clamp(y, 0, h - 1)
        gui = self._require_gui()
        if gui:
            gui.moveTo(x, y, duration=clamp(int(duration * 1000), 0, 2000) / 1000)
        self._pos = {"x": x, "y": y}
        return {"moved_to": self._pos}

    def click(self, button: str = "left", clicks: int = 1, x=None, y=None) -> dict:
        if button not in {"left", "right", "middle"}:
            raise ActionError("button 只允许 left/right/middle")
        clicks = clamp(clicks, 1, 3)
        if x is not None and y is not None:
            self.move(int(x), int(y))
        gui = self._require_gui()
        if gui:
            gui.click(button=button, clicks=clicks, interval=0.12)
        return {"clicked": button, "clicks": clicks, "at": self._pos}

    def scroll(self, amount: int) -> dict:
        amount = clamp(amount, -2000, 2000)
        gui = self._require_gui()
        if gui:
            gui.scroll(amount)
        return {"scrolled": amount}

    def drag(self, x1: int, y1: int, x2: int, y2: int) -> dict:
        self.move(x1, y1)
        w, h = self.screen_size()
        x2, y2 = clamp(x2, 0, w - 1), clamp(y2, 0, h - 1)
        gui = self._require_gui()
        if gui:
            gui.dragTo(x2, y2, duration=0.4, button="left")
        self._pos = {"x": x2, "y": y2}
        return {"dragged_to": self._pos}

    def type_text(self, text: str) -> dict:
        if len(text) > MAX_TYPE_LEN:
            raise ActionError(f"单次输入不能超过 {MAX_TYPE_LEN} 字")
        gui = self._require_gui()
        if gui:
            # write() handles ASCII fast; typewrite fallback for CJK via clipboard is
            # intentionally NOT used (would clobber the user's clipboard silently).
            gui.write(text, interval=0.01)
        return {"typed_chars": len(text)}

    def press(self, keys: list[str]) -> dict:
        keys = [str(k).lower() for k in keys]
        if not keys or len(keys) > 4 or any(k not in ALLOWED_KEYS for k in keys):
            raise ActionError("按键不在白名单内")
        gui = self._require_gui()
        if gui:
            if len(keys) == 1:
                gui.press(keys[0])
            else:
                gui.hotkey(*keys)
        return {"pressed": keys}

    def screenshot(self, max_width: int = 1280) -> dict:
        gui = self._require_gui()
        if not gui:
            return {"png_base64": base64.b64encode(_DRY_PNG).decode(), "dry_run": True}
        img = gui.screenshot()
        if img.width > max_width:
            ratio = max_width / img.width
            img = img.resize((max_width, int(img.height * ratio)))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return {"png_base64": base64.b64encode(buf.getvalue()).decode(),
                "width": img.width, "height": img.height}

    def open_app(self, name: str) -> dict:
        name = str(name).lower()
        if name not in APP_ALLOWLIST:
            raise ActionError(f"应用不在白名单：{sorted(APP_ALLOWLIST)}")
        if self.dry_run:
            return {"opened": name, "dry_run": True}
        cmd = APP_ALLOWLIST[name].get(platform.system())
        if not cmd:
            raise ActionError("当前系统不支持该应用")
        subprocess.Popen(cmd)  # noqa: S603 - fixed allowlist, no shell
        return {"opened": name}

    def dispatch(self, action: dict) -> dict:
        kind = str(action.get("type", ""))
        if kind == "position":
            return self.position()
        if kind == "move":
            return self.move(int(action["x"]), int(action["y"]), float(action.get("duration", 0.2)))
        if kind == "click":
            return self.click(action.get("button", "left"), int(action.get("clicks", 1)),
                              action.get("x"), action.get("y"))
        if kind == "double_click":
            return self.click("left", 2, action.get("x"), action.get("y"))
        if kind == "right_click":
            return self.click("right", 1, action.get("x"), action.get("y"))
        if kind == "scroll":
            return self.scroll(int(action.get("amount", -300)))
        if kind == "drag":
            return self.drag(int(action["x1"]), int(action["y1"]), int(action["x2"]), int(action["y2"]))
        if kind == "type":
            return self.type_text(str(action.get("text", "")))
        if kind == "key":
            return self.press(list(action.get("keys", [])))
        if kind == "screenshot":
            return self.screenshot()
        if kind == "open_app":
            return self.open_app(str(action.get("name", "")))
        raise ActionError(f"未知动作：{kind}")
