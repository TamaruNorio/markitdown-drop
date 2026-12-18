from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from converter import Cancelled, convert_file


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name).resolve()
        self.source = self.folder / "日本語 資料.html"
        self.source.write_text('<html><head><meta charset="utf-8"></head><body><h1>日本語テスト</h1><p>Hello world</p></body></html>', encoding="utf-8")
        self.cancel = threading.Event()

    def test_real_html_conversion(self):
        result = convert_file(self.source, None, self.cancel)
        self.assertEqual(result, self.source.with_suffix(".md"))
        self.assertIn("# 日本語テスト", result.read_text(encoding="utf-8"))
        self.assertEqual(list(self.folder.glob(".markitdown-*")), [])

    def test_existing_output_preserved(self):
        original = self.source.with_suffix(".md")
        original.write_text("keep me", encoding="utf-8")
        result = convert_file(self.source, None, self.cancel)
        self.assertEqual(result.name, "日本語 資料 (2).md")
        self.assertEqual(original.read_text(encoding="utf-8"), "keep me")

    def test_custom_destination(self):
        result = convert_file(self.source, self.folder / "出力", self.cancel)
        self.assertEqual(result.parent, self.folder / "出力")

    def test_markdown_input_is_preserved(self):
        source = self.folder / "input.md"
        source.write_text("# Keep original", encoding="utf-8")
        result = convert_file(source, None, self.cancel)
        self.assertNotEqual(result, source)
        self.assertEqual(source.read_text(encoding="utf-8"), "# Keep original")

    def test_cancel_before_start(self):
        self.cancel.set()
        with self.assertRaises(Cancelled):
            convert_file(self.source, None, self.cancel)
        self.assertFalse(self.source.with_suffix(".md").exists())

    def test_cancel_running_process(self):
        import subprocess
        real_popen = subprocess.Popen
        def slow_process(*args, **kwargs):
            import sys
            return real_popen([sys.executable, "-c", "import time; time.sleep(60)"], **kwargs)
        timer = threading.Timer(0.3, self.cancel.set)
        timer.start()
        try:
            with patch("converter.subprocess.Popen", side_effect=slow_process):
                with self.assertRaises(Cancelled):
                    convert_file(self.source, None, self.cancel)
        finally:
            timer.cancel()
        self.assertEqual(list(self.folder.glob(".markitdown-*")), [])
        self.assertFalse(self.source.with_suffix(".md").exists())

    def test_timeout_removes_temporary_file(self):
        with self.assertRaises(TimeoutError):
            convert_file(self.source, None, self.cancel, timeout=0)
        self.assertEqual(list(self.folder.glob(".markitdown-*")), [])

    def test_failure_preserves_existing_output(self):
        source = self.folder / "broken.docx"
        source.write_bytes(b"not a word document")
        existing = source.with_suffix(".md")
        existing.write_text("keep", encoding="utf-8")
        import subprocess
        import sys
        real_popen = subprocess.Popen
        def failing_process(*args, **kwargs):
            return real_popen([sys.executable, "-c", "import sys; sys.stderr.write('conversion failed'); sys.exit(2)"], **kwargs)
        with patch("converter.subprocess.Popen", side_effect=failing_process):
            with self.assertRaisesRegex(RuntimeError, "conversion failed"):
                convert_file(source, None, self.cancel)
        self.assertEqual(existing.read_text(encoding="utf-8"), "keep")
        self.assertEqual(list(self.folder.glob(".markitdown-*")), [])

    def test_missing_and_directory_input(self):
        with self.assertRaises(FileNotFoundError):
            convert_file(self.folder / "missing.pdf", None, self.cancel)
        with self.assertRaises(ValueError):
            convert_file(self.folder, None, self.cancel)


if __name__ == "__main__":
    unittest.main()
