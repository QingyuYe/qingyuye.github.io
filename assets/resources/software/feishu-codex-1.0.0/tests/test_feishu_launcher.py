"""一行启动器离线检查；只用测试字符串，不接入飞书。"""
import contextlib, importlib.util, io, json, sys, tempfile, types, unittest
from pathlib import Path
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "outputs" / "feishu-codex" / "launch.py"
spec = importlib.util.spec_from_file_location("launcher", path); launcher = importlib.util.module_from_spec(spec); spec.loader.exec_module(launcher)


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.vault_patch = patch.object(launcher, "VAULT", Path(self.temp.name) / "vault"); self.vault_patch.start()
        self.config = {"app_id": "cli_test", "allowed_open_id": "ou_owner", "timeout": 600, "progress_after": 30, "progress_every": 60}

    def tearDown(self): self.vault_patch.stop(); self.temp.cleanup()

    def test_windows_dpapi_roundtrip_does_not_store_plaintext(self):
        secret = "FAKE-TEST-CREDENTIAL-ONLY"
        launcher.save_secret(self.config, secret)
        encrypted = launcher.cache_path(self.config).read_bytes()
        self.assertNotIn(secret.encode(), encrypted); self.assertEqual(launcher.load_secret(self.config), secret)

    def test_credential_cannot_be_reused_as_another_app(self):
        launcher.save_secret(self.config, "TEST-ONLY")
        other = dict(self.config, app_id="cli_other"); launcher.cache_path(other).write_bytes(launcher.cache_path(self.config).read_bytes())
        with self.assertRaisesRegex(RuntimeError, "configure"): launcher.load_secret(other)

    def test_corrupted_credential_requests_reconfiguration(self):
        file = launcher.cache_path(self.config); file.parent.mkdir(parents=True); file.write_bytes(b"not-a-dpapi-blob")
        with self.assertRaisesRegex(RuntimeError, "configure"): launcher.load_secret(self.config)

    def test_invalid_credential_is_not_saved(self):
        for value in ("", " ", "bad secret"):
            with self.assertRaises(ValueError): launcher.save_secret(self.config, value)
        self.assertFalse(launcher.cache_path(self.config).exists())

    def test_atomic_replace_failure_keeps_old_encrypted_credential(self):
        launcher.save_secret(self.config, "old-test-value")
        with patch.object(launcher.os, "replace", side_effect=OSError("test failure")):
            with self.assertRaises(OSError): launcher.save_secret(self.config, "new-test-value")
        self.assertEqual(launcher.load_secret(self.config), "old-test-value")
        self.assertFalse(list(launcher.VAULT.glob("*.tmp")))

    def test_valid_cache_starts_without_prompting_again(self):
        launcher.save_secret(self.config, "TEST-ONLY")
        with patch.object(launcher.getpass, "getpass") as prompt: self.assertEqual(launcher.get_secret(self.config), "TEST-ONLY")
        prompt.assert_not_called()

    def test_first_configuration_prompts_once_and_next_launch_uses_cache(self):
        with patch.object(sys.stdin, "isatty", return_value=True), patch.object(launcher.getpass, "getpass", return_value="TEST-ONLY") as prompt, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(launcher.get_secret(self.config), "TEST-ONLY"); self.assertEqual(launcher.get_secret(self.config), "TEST-ONLY")
        prompt.assert_called_once()

    def test_configure_replaces_cached_credential(self):
        launcher.save_secret(self.config, "old-test-value")
        with patch.object(sys.stdin, "isatty", return_value=True), patch.object(launcher.getpass, "getpass", return_value="new-test-value"), contextlib.redirect_stdout(io.StringIO()): launcher.get_secret(self.config, configure=True)
        self.assertEqual(launcher.load_secret(self.config), "new-test-value")

    def test_plaintext_secret_is_not_allowed_in_connection_config(self):
        config_file = Path(self.temp.name) / "connection.json"
        invalid = dict(self.config, app_secret="not-a-real-secret"); config_file.write_text(json.dumps(invalid), encoding="utf-8")
        with self.assertRaises(ValueError): launcher.load_config(config_file)

    def test_invalid_settings_are_rejected(self):
        config_file = Path(self.temp.name) / "connection.json"
        for values in ({"app_id": None}, {"allowed_open_id": 123}, {"timeout": True}, {"progress_after": 0}):
            config_file.write_text(json.dumps(dict(self.config, **values)), encoding="utf-8")
            with self.assertRaises(ValueError): launcher.load_config(config_file)

    def test_missing_progress_values_default_to_five_minutes(self):
        config_file = Path(self.temp.name) / "connection.json"
        config_file.write_text(json.dumps({"app_id": "cli_test", "allowed_open_id": "ou_owner"}), encoding="utf-8")
        values = launcher.load_config(config_file)
        self.assertEqual(values["progress_after"], 300); self.assertEqual(values["progress_every"], 300)

    def test_secret_is_passed_in_memory_without_environment_or_cli_arguments(self):
        launcher.save_secret(self.config, "TEST-ONLY"); received = []
        fake = types.SimpleNamespace(main=lambda **kwargs: received.append(kwargs))
        old_argv = sys.argv[:]
        with patch.object(launcher, "load_config", return_value=self.config), patch.dict(sys.modules, {"bridge": fake}), patch.object(sys, "argv", [str(path)]):
            with patch.dict(launcher.os.environ, {}, clear=False):
                before = dict(launcher.os.environ); launcher.main(); self.assertEqual(before, dict(launcher.os.environ))
            self.assertNotIn("TEST-ONLY", " ".join(sys.argv)); self.assertIn("ou_owner", sys.argv)
        self.assertEqual(sys.argv, old_argv); self.assertEqual(received[0]["credential_pair"], ("cli_test", "TEST-ONLY"))


if __name__ == "__main__": unittest.main()
