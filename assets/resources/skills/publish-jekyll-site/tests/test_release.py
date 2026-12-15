"""独立模拟远端，验证原子更新、基线变化、源码变化和ZIP内隐私检查。"""
import importlib.util, io, json, tempfile, unittest, zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/site_release.py"
spec = importlib.util.spec_from_file_location("site_release", SCRIPT); release = importlib.util.module_from_spec(spec); spec.loader.exec_module(release)


class Remote:
    def __init__(self):
        self.current = "base"; self.commits = {"base": "tree0"}; self.trees = {"tree0": {"note.md": release.blob_sha(b"old"), "unrelated.txt": release.blob_sha(b"keep")}}; self.blobs = {}; self.writes = 0
    def head(self, branch): return self.current
    def tree(self, commit):
        tree = self.commits[commit]; return tree, dict(self.trees[tree])
    def request(self, path, method="GET", body=None):
        self.writes += 1
        if path == "/git/blobs":
            import base64
            data = base64.b64decode(body["content"]); sha = release.blob_sha(data); self.blobs[sha] = data; return {"sha": sha}
        if path == "/git/trees":
            files = dict(self.trees[body["base_tree"]]); files.update({item["path"]: item["sha"] for item in body["tree"]}); self.trees["next-tree"] = files; return {"sha": "next-tree"}
        if path == "/git/commits": self.commits["next-commit"] = body["tree"]; return {"sha": "next-commit", "html_url": "https://example.invalid/commit"}
        if path.startswith("/git/refs/heads/"): assert body["force"] is False; self.current = body["sha"]; return {}
        raise AssertionError("Unexpected remote operation")


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name); (self.root / "stage").mkdir(); (self.root / "stage/note.md").write_bytes(b"new"); self.api = Remote()
        self.spec = {"repository": "OWNER/REPOSITORY", "branch": "main", "stage": "stage", "message": "Publish notes", "files": ["note.md"], "expected_base_commit": "base"}
    def tearDown(self): self.temp.cleanup()
    def test_atomic_update_preserves_unrelated_file(self):
        plan = release.make_plan(self.spec, self.root, self.api); result = release.apply_plan(plan, self.api, self.root / "result.json"); _, files = self.api.tree(result["commit"])
        self.assertEqual(files["unrelated.txt"], release.blob_sha(b"keep")); self.assertEqual(files["note.md"], release.blob_sha(b"new")); self.assertEqual(result["changed_files"], 1)
    def test_changed_stage_refuses_all_remote_writes(self):
        plan = release.make_plan(self.spec, self.root, self.api); (self.root / "stage/note.md").write_bytes(b"changed")
        with self.assertRaises(ValueError): release.apply_plan(plan, self.api, self.root / "result.json")
        self.assertEqual(self.api.writes, 0)
    def test_concurrent_branch_change_refuses_all_remote_writes(self):
        plan = release.make_plan(self.spec, self.root, self.api); self.api.current = "someone-else"
        with self.assertRaises(ValueError): release.apply_plan(plan, self.api, self.root / "result.json")
        self.assertEqual(self.api.writes, 0)
    def test_stale_snapshot_refuses_plan(self):
        self.spec["expected_base_commit"] = "outdated"
        with self.assertRaises(ValueError): release.make_plan(self.spec, self.root, self.api)
    def test_secret_inside_zip_is_rejected(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive: archive.writestr("settings.txt", "ghp_" + "A" * 40)
        with self.assertRaises(ValueError): release.inspect_payload("resource.zip", buffer.getvalue())
    def test_zip_traversal_is_rejected(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive: archive.writestr("../../outside.txt", "example")
        with self.assertRaises(ValueError): release.inspect_payload("resource.zip", buffer.getvalue())


if __name__ == "__main__": unittest.main()
