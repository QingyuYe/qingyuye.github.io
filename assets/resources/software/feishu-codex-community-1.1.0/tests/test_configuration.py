"""离线检查公开配置、权限、依赖锁与bridge内保护，不接触实际账号。"""
import importlib.util, json, os, unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bootstrap", ROOT / "bootstrap.py"); bootstrap = importlib.util.module_from_spec(spec); spec.loader.exec_module(bootstrap)


class ConfigurationTests(unittest.TestCase):
    def test_generated_profile_preserves_workspace_permissions_and_rules(self):
        config = bootstrap.make_profile("cli_test", "ou_test", ROOT / "workspace", Path("C:/Tools/codex.exe")); profile = config["profiles"]["codex"]
        self.assertEqual(profile["permissions"], {"defaultAccess": "workspace", "maxAccess": "workspace"}); self.assertFalse(profile["codex"]["ignoreRules"])
        self.assertEqual(profile["preferences"]["maxConcurrentRuns"], 1); self.assertEqual(profile["preferences"]["cotMessages"], "off")

    def test_secret_is_only_an_exec_reference(self):
        profile = bootstrap.make_profile("cli_test", "ou_test", ROOT / "workspace", Path("C:/Tools/codex.exe"))["profiles"]["codex"]
        self.assertEqual(profile["accounts"]["app"]["secret"], {"source": "exec", "provider": "windows-dpapi", "id": "app-cli_test"})
        self.assertNotIn("secret", profile["secrets"]["providers"]["windows-dpapi"].get("env", {}))

    def test_setup_refuses_nested_bridge_installation(self):
        with patch.dict(os.environ, {"LARK_CHANNEL": "1"}):
            with self.assertRaisesRegex(RuntimeError, "local Windows terminal"): bootstrap.host_only()

    def test_npm_lock_is_exact_and_has_integrity(self):
        lock = json.loads((ROOT / "runtime-lock/package-lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock["packages"][""]["dependencies"]["lark-channel-bridge"], "0.7.1")
        self.assertEqual(lock["packages"]["node_modules/lark-channel-bridge"]["version"], "0.7.1")
        self.assertTrue(all(value.get("integrity") for key, value in lock["packages"].items() if key))


if __name__ == "__main__": unittest.main()
