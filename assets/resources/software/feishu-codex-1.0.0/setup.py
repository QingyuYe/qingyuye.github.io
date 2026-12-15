"""安装独立环境或填写非敏感连接配置；不会输入、读取或复制密钥。"""
import argparse, json, re, shutil, subprocess, sys, venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT / "outputs" / "feishu-codex"
PYTHON = ROOT / "work" / "feishu-venv" / "Scripts" / "python.exe"


def configure():
    # 只写 App ID 和本人 open_id；Secret 由 launch.py 在终端隐藏输入。
    values = {}
    for key, pattern, label in (("app_id", r"cli_[A-Za-z0-9_-]+", "App ID"), ("allowed_open_id", r"ou_[A-Za-z0-9_-]+", "Your open_id")):
        value = input(label + ": ").strip()
        if not re.fullmatch(pattern, value) or "REPLACE_ME" in value: raise ValueError(label + " is invalid")
        values[key] = value
    values.update(timeout=600, progress_after=300, progress_every=300)
    target = APP / "connection.json"
    if target.exists() and input("Replace connection.json? [y/N]: ").strip().lower() != "y": return
    target.write_text(json.dumps(values, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Configuration saved. No secret was requested or stored.")


def install():
    if sys.platform != "win32" or sys.version_info < (3, 10): raise RuntimeError("Use Windows and Python 3.10+; Python 3.13 is the reference environment.")
    (ROOT / "work" / "feishu-tasks").mkdir(parents=True, exist_ok=True)
    if not PYTHON.exists(): venv.EnvBuilder(with_pip=True).create(PYTHON.parents[1])
    subprocess.run([str(PYTHON), "-m", "pip", "install", "-r", str(APP / "requirements.txt")], check=True)
    print("Environment ready. Run identify mode, then: py -3.13 setup.py configure")


def check():
    print("Python environment: " + ("ready" if PYTHON.exists() else "missing; run setup.py install"))
    cli = shutil.which("codex.exe")
    print("Native codex.exe: " + ("found" if cli else "missing from PATH"))
    config = APP / "connection.json"
    if config.exists():
        sys.path.insert(0, str(APP)); import launch
        values = launch.load_config(config)
        if any("REPLACE_ME" in values[key] for key in ("app_id", "allowed_open_id")): raise ValueError("Replace the template identifiers")
        print("Connection configuration: valid (identifiers hidden)")
    else: print("Connection configuration: missing; run setup.py configure after identification")
    print("This check does not inspect credential caches or test network/model access.")


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("mode", nargs="?", default="install", choices=("install", "configure", "check"))
    {"install": install, "configure": configure, "check": check}[parser.parse_args().mode]()


if __name__ == "__main__":
    try: main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error: print(str(error), file=sys.stderr); raise SystemExit(1)
