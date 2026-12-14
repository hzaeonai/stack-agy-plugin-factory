"""脚手架冒烟测试：生成 → 校验文件与占位符（不依赖网络与 npm）。"""
import json
import os
import shutil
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
                        "web/src/i18n.ts", "web/src/main.tsx", "web/src/styles/global.css", "web/tsconfig.json",
                        "web/src/ui/Panel.tsx", "web/src/ui/usePanelNavigation.ts", "web/playwright.config.mjs",
                        "web/ui-tests/mock-host.mjs", "web/ui-tests/ego.mjs", "web/ui-tests/panel.spec.mjs",
                        ".github/workflows/verify.yml",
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

    def test_ui_scaffolds_without_installed_plugins(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            home = root / "home"
            home.mkdir()
            script = Path(shutil.copyfile(SCAFFOLD, root / "scaffold.py"))
            result = subprocess.run(
                [sys.executable, "-I", str(script), "standalone-ui", "--dir", str(root)],
                cwd=root,
                env={"HOME": str(home), "USERPROFILE": str(home), "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")},
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            web = root / "standalone-ui" / "web" / "src"
            self.assertIn(".card {", (web / "styles" / "global.css").read_text())
            self.assertIn("./styles/global.css", (web / "main.tsx").read_text())
            self.assertIn("<PanelCard", (web / "App.tsx").read_text())
            package = json.loads((web.parents[1] / "package.json").read_text())
            self.assertIn("npm run test:ui", package["scripts"]["verify"])
            self.assertIn("run test:ui:ci", package["scripts"]["verify:ci"])
            web_package = json.loads((web.parent / "package.json").read_text())
            self.assertEqual(web_package["scripts"]["test:ui"], "node ui-tests/ego.mjs")
            workflow = (web.parents[1] / ".github/workflows/verify.yml").read_text()
            self.assertIn("npm run verify:ci", workflow)
            self.assertEqual(list(home.iterdir()), [])

    def test_rejects_bad_name(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("Bad_Name", "--dir", d).returncode, 2)


if __name__ == "__main__":
    unittest.main()
