"""一行启动顾汐；首次本机输入新密钥，之后由 Windows 当前账户解密加载。"""
import argparse, ctypes, getpass, json, os, re, sys, tempfile
from ctypes import wintypes
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[1]
CONFIG = FOLDER / "connection.json"
VAULT = ROOT / "work" / "feishu-runtime" / "credentials"


class DataBlob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_ubyte))]


def crypt(data, decrypt=False):
    # DPAPI 默认绑定当前 Windows 用户；不启用允许本机任意用户解密的 LOCAL_MACHINE 标志。
    if os.name != "nt": raise RuntimeError("此启动器只适用于 Windows。")
    if not data: raise ValueError("加密数据不能为空。")
    library = ctypes.WinDLL("crypt32", use_last_error=True); kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    protect = library.CryptProtectData; unprotect = library.CryptUnprotectData
    protect.argtypes = [ctypes.POINTER(DataBlob), wintypes.LPCWSTR, ctypes.POINTER(DataBlob), ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(DataBlob)]
    unprotect.argtypes = [ctypes.POINTER(DataBlob), ctypes.POINTER(wintypes.LPWSTR), ctypes.POINTER(DataBlob), ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(DataBlob)]
    protect.restype = unprotect.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]; kernel.LocalFree.restype = ctypes.c_void_p
    buffer = ctypes.create_string_buffer(data, len(data)); incoming = DataBlob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte))); outgoing = DataBlob()
    try:
        ok = unprotect(ctypes.byref(incoming), None, None, None, None, 1, ctypes.byref(outgoing)) if decrypt else protect(ctypes.byref(incoming), "Feishu Codex credential", None, None, None, 1, ctypes.byref(outgoing))
        if not ok: raise ctypes.WinError(ctypes.get_last_error())
        return ctypes.string_at(outgoing.pbData, outgoing.cbData)
    finally:
        ctypes.memset(buffer, 0, len(data))
        if outgoing.pbData:
            ctypes.memset(outgoing.pbData, 0, outgoing.cbData); kernel.LocalFree(ctypes.cast(outgoing.pbData, ctypes.c_void_p))


def load_config(path=CONFIG):
    config = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(config, dict): raise ValueError("connection.json 必须为 JSON 对象。")
    if not isinstance(config.get("app_id"), str) or not re.fullmatch(r"cli_[A-Za-z0-9_-]+", config["app_id"]): raise ValueError("App ID 格式错误。")
    if not isinstance(config.get("allowed_open_id"), str) or not re.fullmatch(r"ou_[A-Za-z0-9_-]+", config["allowed_open_id"]): raise ValueError("open_id 格式错误。")
    for key, default, minimum in (("timeout", 600, 30), ("progress_after", 300, 5), ("progress_every", 300, 15)):
        value = config.get(key, default)
        if type(value) is not int or not minimum <= value <= 3600: raise ValueError(key + " 范围错误。")
        config[key] = value
    if any("secret" in str(key).lower() or "token" in str(key).lower() for key in config): raise ValueError("不要把 Secret 或令牌写进 connection.json。")
    return config


def cache_path(config): return VAULT / (config["app_id"] + ".dpapi")


def save_secret(config, secret):
    secret = secret.strip()
    if not secret or any(char.isspace() for char in secret): raise ValueError("App Secret 不能为空或包含空白。")
    payload = json.dumps({"schema": 1, "app_id": config["app_id"], "app_secret": secret}, ensure_ascii=False).encode("utf-8")
    encrypted = crypt(payload); path = cache_path(config); path.parent.mkdir(parents=True, exist_ok=True)
    # 临时文件和最终文件都只含密文；写完后原子替换，失败时保留旧凭据。
    descriptor, temporary = tempfile.mkstemp(prefix="credential-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream: stream.write(encrypted); stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if Path(temporary).exists(): Path(temporary).unlink()
    return secret


def load_secret(config):
    try:
        payload = json.loads(crypt(cache_path(config).read_bytes(), decrypt=True).decode("utf-8"))
        if not isinstance(payload, dict) or payload.get("schema") != 1 or payload.get("app_id") != config["app_id"]: raise ValueError("credential mismatch")
        secret = payload.get("app_secret")
        if not isinstance(secret, str) or not secret or any(char.isspace() for char in secret): raise ValueError("invalid credential")
        return secret
    except (OSError, ValueError, UnicodeError, KeyError, TypeError):
        raise RuntimeError("无法读取已保存凭据；请在启动命令末尾加 --configure，重新输入新密钥。") from None


def get_secret(config, configure=False):
    if not configure and cache_path(config).exists(): return load_secret(config)
    if not sys.stdin.isatty(): raise RuntimeError("首次配置需要在电脑 PowerShell 窗口运行，并按提示输入新密钥。")
    print("首次配置或更新凭据：请输入在飞书后台重置后的新 App Secret，只需输入一次。", flush=True)
    secret = getpass.getpass("New App Secret (hidden): ")
    return save_secret(config, secret)



if __name__ == "__main__": print("Use the package root Start-Feishu.cmd entry point.")
