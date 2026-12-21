import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class BuildOutputTests(unittest.TestCase):
    def test_preview_keeps_deployed_output_intact(self):
        entrypoint = Path(__file__).with_name("main.py").resolve()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "static").mkdir()
            (root / "content").mkdir()
            (root / "static" / "theme.css").write_text("", encoding="utf-8")
            (root / "content" / "index.md").write_text("# Home\n", encoding="utf-8")
            (root / "template.html").write_text(
                '<link href="/theme.css">{{ Content }}', encoding="utf-8"
            )

            subprocess.run(
                [sys.executable, str(entrypoint), "/site_generator/"],
                cwd=root,
                check=True,
                capture_output=True,
            )
            deployed = root / "docs" / "index.html"
            before = deployed.read_bytes()
            self.assertIn(b'href="/site_generator/theme.css"', before)

            subprocess.run(
                [sys.executable, str(entrypoint), "--preview"],
                cwd=root,
                check=True,
                capture_output=True,
            )

            self.assertEqual(deployed.read_bytes(), before)
            preview = root / ".preview-site" / "index.html"
            self.assertIn(b'href="/theme.css"', preview.read_bytes())
