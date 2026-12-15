"""社区版一行启动；复用原有应用和 DPAPI 凭据，工作区内保存配置及日志。"""
import argparse, json, os, shutil, subprocess, sys, urllib.parse, urllib.request, webbrowser
from pathlib import Path
from launch import FOLDER, ROOT, get_secret, load_config, load_secret

STATE = ROOT / "work/lark-channel-state"
ENTRY = ROOT / "work/lark-channel-runtime/node_modules/lark-channel-bridge/bin/lark-channel-bridge.mjs"


def console_request(action):
    sidecar = json.loads((STATE / "ui.json").read_text(encoding="utf-8")); url = urllib.parse.urlsplit(sidecar["url"])
    if url.scheme != "http" or url.hostname != "127.0.0.1": raise RuntimeError("本地控制台地址不合法。")
    token = sidecar.get("token") or urllib.parse.parse_qs(url.query)["token"][0]
    address = urllib.parse.urlunsplit((url.scheme, url.netloc, "/api/profiles/" + action, "", ""))
    request = urllib.request.Request(address, data=b'{"profile":"codex"}', headers={"x-ui-token": token, "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response: return json.loads(response.read())


def old_receiver_running():
    import msvcrt
    path = ROOT / "work/feishu-runtime/receiver.lock"
    if not path.exists(): return False
    with path.open("r+b") as stream:
        try: msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError: return True
        msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1); return False


def main():
    if os.environ.get("LARK_CHANNEL") == "1": raise RuntimeError("Run the launcher from a local Windows terminal, outside a running bridge.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true"); parser.add_argument("--configure", action="store_true")
    parser.add_argument("--console", action="store_true", help="打开已运行 bridge 的本地控制台")
    parser.add_argument("--stop", action="store_true", help="通过本地控制台停止 guxi 接收器")
    parser.add_argument("--headless", action="store_true", help="关闭本地网页控制台，仅前台接收")
    options = parser.parse_args(); config = load_config(); node = shutil.which("node.exe") or shutil.which("node")
    if not node or not ENTRY.is_file() or not (STATE / "config.json").is_file(): raise RuntimeError("Community runtime missing; see 社区版使用说明.md")
    if options.console or options.stop:
        sidecar = json.loads((STATE / "ui.json").read_text(encoding="utf-8")); url = urllib.parse.urlsplit(sidecar["url"])
        if url.scheme != "http" or url.hostname != "127.0.0.1": raise RuntimeError("本地控制台地址不合法。")
        if options.console: webbrowser.open(sidecar["url"]); return
        console_request("stop")
        print("GuXi receiver stopped. Local console remains available."); return
    if options.configure: get_secret(config, configure=True)
    else: get_secret(config)
    if options.check:
        print("Community bridge: 0.7.1. Config: OK. Windows credential: ready.")
        print("Legacy receiver: " + ("RUNNING; stop it with Ctrl+C before switching." if old_receiver_running() else "stopped."))
        return
    if old_receiver_running(): raise RuntimeError("旧版接收器仍在运行，请先到原 PowerShell 窗口按 Ctrl+C，再重新运行这一条命令。")
    if not options.headless and (STATE / "ui.json").exists():
        try: console_request("start")
        except (OSError, ValueError): pass
        else: print("GuXi receiver is online. Run Start-GuXi.cmd --console to open the console."); return
    root = json.loads((STATE / "config.json").read_text(encoding="utf-8")); profile = root["profiles"]["codex"]
    print("顾汐社区版：共享目录 " + profile["workspaces"]["default"], flush=True)
    print("运行过程：查看飞书过程卡片；本地控制台链接将在下面显示。Ctrl+C 停止。", flush=True)
    env = os.environ.copy(); env["LARK_CHANNEL_HOME"] = str(STATE)
    args = [node, str(ENTRY), "run", "--config", str(STATE / "config.json"), "--profile", "codex", "--skip-check-lark-cli"]
    if not options.headless: args.append("--web-ui")
    process = subprocess.Popen(args, cwd=ROOT, env=env)
    try: raise SystemExit(process.wait())
    except KeyboardInterrupt:
        # 同一个控制台的 Ctrl+C 同时交给 Node；给 supervisor 时间关闭卡片和会话记录。
        try: process.wait(timeout=15)
        except subprocess.TimeoutExpired: process.terminate(); process.wait(timeout=5)
        print("\nStopped.")


if __name__ == "__main__":
    try: main()
    except (RuntimeError, ValueError, OSError) as error: print("Startup failed: " + str(error)); raise SystemExit(1)
