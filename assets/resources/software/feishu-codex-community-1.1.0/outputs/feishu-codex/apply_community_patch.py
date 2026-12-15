"""对固定0.7.1应用可复现补丁；保留原版，使用相对导入，拒绝未知上游字节。"""
import hashlib, json, shutil
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[1]
PACKAGE = ROOT / "work/lark-channel-runtime/node_modules/lark-channel-bridge"


def patch(package=PACKAGE):
    if json.loads((package / "package.json").read_text(encoding="utf-8"))["version"] != "0.7.1": raise RuntimeError("Patch requires lark-channel-bridge 0.7.1")
    target = package / "dist/cli.js"; backup = target.with_name("cli.upstream.js"); original = backup.read_bytes() if backup.exists() else target.read_bytes()
    reference = json.loads((FOLDER / "upstream-reference.json").read_text(encoding="utf-8"))
    if hashlib.sha256(original).hexdigest() != reference["cli_sha256"]: raise RuntimeError("Unknown upstream CLI bytes; no patch applied")
    text = original.decode("utf-8"); start = text.index("async function* createEventStream2(child, stderrChunks, getError, getStopReason) {"); end = text.index("\nasync function waitForExitCode(child)", start)
    text = text[:start] + "async function* createEventStream2(child, stderrChunks, getError, getStopReason) {\n  yield* createGuXiEventStream(child, stderrChunks, getError, getStopReason, new CodexJsonlTranslator());\n}\n" + text[end:]
    old = "new Supervisor({ configPath, rootDir: appPaths2.rootDir })"
    if text.count(old) != 2: raise RuntimeError("Unexpected supervisor source; no patch applied")
    text = text.replace(old, "new Supervisor({ configPath, rootDir: appPaths2.rootDir, runPreflight: !opts.skipCheckLarkCli })")
    text = 'import { createGuXiEventStream } from "./guxi-progress-stream.mjs";\n' + text
    if not backup.exists(): backup.write_bytes(original)
    shutil.copyfile(FOLDER / "progress_stream.mjs", target.with_name("guxi-progress-stream.mjs")); target.write_text(text, encoding="utf-8", newline="\n")
    complete = FOLDER / "community-patch"; complete.mkdir(exist_ok=True); shutil.copyfile(target, complete / "cli.js"); shutil.copyfile(FOLDER / "progress_stream.mjs", complete / "guxi-progress-stream.mjs")
    print("Community bridge patch ready: pinned 0.7.1, relative imports, original retained.")


if __name__ == "__main__": patch()
