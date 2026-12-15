"""社区桥接迁移包：本机安装、非敏感配置与只读检查；不迁移旧会话或密钥。"""
import argparse, json, os, re, shutil, subprocess, sys, venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT / "outputs/feishu-codex"
RUNTIME = ROOT / "work/lark-channel-runtime"
STATE = ROOT / "work/lark-channel-state"
PYTHON = ROOT / "work/feishu-venv/Scripts/python.exe"
sys.path.insert(0, str(APP))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def host_only():
    # 禁止从运行中的 bridge 执行安装、配置或另起实例，避免触碰当前 profile。
    if os.environ.get("LARK_CHANNEL") == "1": raise RuntimeError("Run this action in a local Windows terminal, outside a running bridge.")
    if os.name != "nt": raise RuntimeError("This release requires Windows.")


def install():
    host_only(); node = shutil.which("node.exe"); npm = shutil.which("npm.cmd")
    if not node or not npm: raise RuntimeError("Install Node.js 20.12+ and reopen the terminal.")
    version = tuple(map(int, subprocess.check_output([node, "--version"], text=True).strip().lstrip("v").split(".")))
    if version < (20, 12, 0): raise RuntimeError("Node.js 20.12+ required.")
    npm_cli = Path(npm).parent / "node_modules/npm/bin/npm-cli.js"
    if not npm_cli.is_file(): raise RuntimeError("Cannot find npm-cli.js beside npm.cmd; use the official Node.js installer.")
    RUNTIME.mkdir(parents=True, exist_ok=True)
    for name in ("package.json", "package-lock.json"): shutil.copyfile(ROOT / "runtime-lock" / name, RUNTIME / name)
    subprocess.run([node, str(npm_cli), "ci", "--omit=dev", "--no-audit", "--no-fund", "--cache", str(ROOT / "work/npm-cache")], cwd=RUNTIME, check=True)
    if not PYTHON.exists(): venv.EnvBuilder(with_pip=False).create(PYTHON.parents[1])
    subprocess.run([str(PYTHON), str(APP / "apply_community_patch.py")], check=True)
    print("Installed locked bridge 0.7.1 and portable patches. Next: py -3.13 bootstrap.py configure")


def make_profile(app_id, owner, workspace, codex, python_path=PYTHON):
    # SecretRef 只含私有管道入口，不含 Secret；权限固定在工作区级别。
    provider = {"source": "exec", "command": str(python_path), "args": [str(APP / "dpapi_provider.py")], "passEnv": ["SYSTEMROOT", "WINDIR", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "PATH", "COMSPEC", "TEMP", "TMP"], "noOutputTimeoutMs": 15000, "maxOutputBytes": 65536}
    profile = {"schemaVersion": 2, "agentKind": "codex", "mode": "personal", "accounts": {"app": {"id": app_id, "secret": {"source": "exec", "provider": "windows-dpapi", "id": "app-" + app_id}, "tenant": "feishu"}}, "secrets": {"providers": {"windows-dpapi": provider}}, "preferences": {"messageReply": "card", "messageReplyMigrated": True, "showToolCalls": True, "cotMessages": "off", "maxConcurrentRuns": 1, "runIdleTimeoutMinutes": 0}, "access": {"allowedUsers": [owner], "allowedChats": [], "admins": [owner], "requireMentionInGroup": True}, "workspaces": {"default": str(workspace)}, "permissions": {"defaultAccess": "workspace", "maxAccess": "workspace"}, "codex": {"binaryPath": str(codex), "inheritCodexHome": True, "ignoreUserConfig": False, "ignoreRules": False}, "comments": {}, "meeting": {"enabled": False}, "larkCli": {"identityPreset": "bot-only"}}
    return {"schemaVersion": 2, "activeProfile": "codex", "preferences": {}, "migrations": {"permissionDefaultsV1": ["codex"]}, "profiles": {"codex": profile}}


def configure():
    host_only()
    if not PYTHON.exists(): raise RuntimeError("Run install first.")
    if (STATE / "config.json").exists() or (APP / "connection.json").exists(): raise RuntimeError("Existing configuration preserved. Use the local console to edit it; this command never overwrites it.")
    app_id = input("App ID (cli_...): ").strip(); owner = input("Your open_id in this app (ou_...): ").strip()
    if not re.fullmatch(r"cli_[A-Za-z0-9_-]+", app_id) or not re.fullmatch(r"ou_[A-Za-z0-9_-]+", owner) or any("REPLACE_ME" in value for value in (app_id, owner)): raise ValueError("Replace identifiers with values verified for your own app.")
    workspace = Path(input("Shared workspace (Enter = package workspace): ").strip() or str(ROOT / "workspace")).expanduser().resolve()
    if workspace == workspace.anchor or workspace == Path.home() or workspace == Path(workspace.anchor): raise ValueError("Choose a dedicated project directory.")
    codex = shutil.which("codex.exe")
    if not codex: raise RuntimeError("Native codex.exe missing from PATH; install and log in locally first.")
    workspace.mkdir(parents=True, exist_ok=True)
    for name in ("AGENTS.md", "persona.md"):
        if not (workspace / name).exists(): shutil.copyfile(ROOT / "templates" / name, workspace / name)
    write(APP / "connection.json", {"app_id": app_id, "allowed_open_id": owner, "timeout": 600, "progress_after": 300, "progress_every": 300})
    write(STATE / "config.json", make_profile(app_id, owner, workspace, codex)); (STATE / "active-profile").write_text("codex\n", encoding="utf-8")
    print("Non-secret configuration created. Start-Feishu.cmd --configure will request Secret locally.")


def check():
    print("Node: " + ("found" if shutil.which("node.exe") else "missing"))
    print("Native Codex: " + ("found" if shutil.which("codex.exe") else "missing"))
    print("Python environment: " + ("ready" if PYTHON.exists() else "not installed"))
    manifest = RUNTIME / "node_modules/lark-channel-bridge/package.json"
    print("Bridge 0.7.1: " + ("ready" if manifest.exists() and json.loads(manifest.read_text(encoding="utf-8"))["version"] == "0.7.1" else "missing or different version"))
    print("Local profile: " + ("configured" if (STATE / "config.json").exists() else "not configured"))
    print("No credential caches were read; network, login and end-to-end delivery were not checked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("action", choices=("install", "configure", "check")); args = parser.parse_args()
    try: {"install": install, "configure": configure, "check": check}[args.action]()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error: print("Setup failed: " + str(error)); raise SystemExit(1)
