"""脚手架冒烟测试：生成 → 校验文件与占位符（不依赖网络与 npm）。"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCAFFOLD = Path(__file__).resolve().parents[1] / "scripts" / "scaffold.py"


def run(*args):
    return subprocess.run([sys.executable, str(SCAFFOLD), *args], capture_output=True, text=True)


class ScaffoldTest(unittest.TestCase):
    def test_generates_complete_repo(self):
        with tempfile.TemporaryDirectory() as d:
            r = run("acme-board", "--dir", d, "--hook", "--skill")
            self.assertEqual(r.returncode, 0, r.stderr)
            root = Path(d) / "acme-board"
            for rel in ["plugin/plugin.json", "plugin/mcp_config.json", "plugin/hooks.json",
                        "plugin/server/index.mjs", "plugin/bin/run-node.sh", "web/src/App.tsx",
                        "tests/mcp-server.test.mjs", "install.sh", "plugin/skills/acme-board/SKILL.md"]:
                self.assertTrue((root / rel).is_file(), rel)
            self.assertEqual(json.loads((root / "plugin/plugin.json").read_text())["name"], "acme-board")
            for f in root.rglob("*"):
                if f.is_file():
                    self.assertNotIn("__NAME__", f.read_text(errors="ignore"), f)

    def test_optional_parts_and_refuse_existing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("x-demo", "--dir", d).returncode, 0)
            self.assertFalse((Path(d) / "x-demo/plugin/hooks.json").exists())
            self.assertNotEqual(run("x-demo", "--dir", d).returncode, 0)

    def test_rejects_bad_name(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("Bad_Name", "--dir", d).returncode, 2)


if __name__ == "__main__":
    unittest.main()
