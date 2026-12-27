# Muse 工作台 · 本人授权电脑控制

类似 Codex 的工作台 + 本地代理：在**自己电脑**上运行代理，经本人配对同意后，
工作台可自动移动/点击鼠标、滚轮、拖拽、输入文字、按白名单按键、截图回传、
打开白名单应用，并带 40 个技能库、多 Muse 账号登记与上下文交接包。

> 这是本人授权的自动化工具，不是远程入侵工具：无隐藏运行、无开机自启后门、
> 无密码/cookie 提取、无绕验证码。代理窗口可见，同意码只显示在本地，
> 紧急停止随时可用。只能装在你自己的电脑上。

## 快速开始（Windows）

```powershell
git clone https://github.com/dajiejiebifenggang-crypto/muse-workbench-agent.git
cd muse-workbench-agent
powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1
python -m agent.server --dry-run   # 先模拟模式练一遍，不动真鼠标
python -m agent.server             # 正式：真实鼠标键盘
```

浏览器打开 `http://127.0.0.1:8765/`：

1. 填本地窗口显示的配对令牌（只显示一次，存密码管理器）。
2. 点「获取同意码」，把本地窗口的 6 位码填回工作台。
3. 授权 30 分钟内可点鼠标方向键、点击、截图、输入文字。
4. 紧急停止：工作台红按钮 / 鼠标甩到屏幕角落 / 本地窗口 Ctrl+C。

macOS / Linux：`bash scripts/install_unix.sh && python3 -m agent.server`
（macOS 需在系统设置给终端开「辅助功能」和「屏幕录制」权限。）

## 能做什么 / 不能做什么

| 能 | 不能（设计上就没有） |
|---|---|
| 鼠标移动/左右双击/拖拽/滚轮 | 隐藏运行、偷偷开机自启 |
| 输入文字、白名单按键/组合键 | 执行任意 shell 命令、删文件 |
| 截图回传、打开白名单应用 | 提取密码、cookie、浏览器数据 |
| 40 技能库、任务队列、审计日志 | 绕验证码/风控、刷量批量私信 |
| 多账号登记、上下文交接包 | 替你登录/切换 Muse 账号、读真实额度 |

多账号说明：工作台只登记账号备注和手动额度标记，**不存密码**。
额度用完时在 Muse 里手动切备用账号，导入导出的上下文交接包即可续跑，
任务和对话历史不绑账号、不会丢。

## 安全模型

- 默认只绑 `127.0.0.1`；局域网绑定需显式 `--allow-lan` 并套 VPN/HTTPS。
- 配对令牌只存哈希（`~/.muse-workbench/config.json`，权限 600）。
- 控制会话 = 配对令牌 + 本地 6 位同意码，30 分钟过期，5 次输错作废。
- 审计日志 `~/.muse-workbench/audit.jsonl` 只记动作类型，
  输入文字和截图永不落日志。
- 详见 [SECURITY.md](SECURITY.md)、[docs/架构说明.md](docs/架构说明.md)。

## 目录

```
agent/      本地代理（server / actions / security）
workbench/  工作台网页（单文件）
skills/     40 个技能库 skills.json
scripts/    Windows / Unix 安装启动脚本
tests/      安全与动作单元测试
docs/       架构与操作说明
```

## 测试

```bash
python -m pytest tests -q        # 或 python -m unittest discover tests
python -m agent.server --dry-run --test-code 123456
```

## 许可证

MIT。PyAutoGUI / Pillow 为其各自许可证。仅限在自己的设备上、经本人同意使用。

## 电脑App下载

Windows exe直链（GitHub云端编译，启动自动查更新）：https://github.com/dajiejiebifenggang-crypto/muse-workbench-agent/releases/latest/download/MuseWorkbench.exe

双击运行自动打开工作台 http://127.0.0.1:8765/ ，首次显示配对令牌请保存。更新GitHub代码打新标签即自动编译新版，exe启动自动升级。

## v1.2.1 修复：打开 127.0.0.1:8765 显示 {"error":"not found"}
v1.2.0 云端编译漏打包 workbench/skills。v1.2.1 把工作台页面和技能库
嵌入代码（agent/_assets.py）兜底，workflow 强制 --add-data 并加冒烟测试
（exe 必须能打开 / 且 skills>=1 才发布）。旧 exe 启动会自动升级到新版；
若没自动升级，重新下载 Release 的 MuseWorkbench.exe 覆盖即可。
