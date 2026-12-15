"""把现有 Windows DPAPI 凭据经私有管道交给社区 bridge，不输出到日志。"""
import json, sys
from launch import load_config, load_secret


def main():
    config = load_config(); key = "app-" + config["app_id"]
    if sys.argv[1:] == ["--check"]:
        load_secret(config); print("Windows credential: ready."); return
    request = json.loads(sys.stdin.read(65537))
    if request.get("protocolVersion") != 1 or request.get("provider") != "windows-dpapi" or request.get("ids") != [key]:
        raise ValueError("Unsupported credential request")
    # stdout 是 bridge 的管道协议；请勿直接手工调用或记录其内容。
    sys.stdout.write(json.dumps({"values": {key: load_secret(config)}})); sys.stdout.flush()


if __name__ == "__main__":
    try: main()
    except Exception:
        sys.stderr.write("Windows credential unavailable. Run Start-GuXi.cmd --configure locally.\n"); raise SystemExit(1)
