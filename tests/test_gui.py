"""Integration checks for Tk queue updates and native D&D path parsing."""
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest

from tkinterdnd2 import TkinterDnD
from app import Application


class GuiTests(unittest.TestCase):
    def test_drop_batch_and_progress(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            files = [folder / '日本語 空白.html', folder / 'another.html']
            for path in files:
                path.write_text('<h1>Example</h1>', encoding='utf-8')
            root = TkinterDnD.Tk()
            root.withdraw()
            app = Application(root, True)
            try:
                data = root.tk.call('format', '%s', root.tk.call('list', *(str(p) for p in files)))
                app.on_drop(SimpleNamespace(data=data))
                app.on_drop(SimpleNamespace(data=data))
                self.assertEqual(len(app.paths), 2, 'duplicate drops must be ignored')
                app.start()
                deadline = time.monotonic() + 60
                while app.busy and time.monotonic() < deadline:
                    root.update()
                    time.sleep(0.02)
                self.assertFalse(app.busy)
                self.assertEqual(len(app.outputs), 2)
                self.assertEqual(float(app.progress['value']), 2)
                self.assertIn('成功 2 件', app.status.get())
                self.assertTrue(all(path.exists() for path in app.outputs.values()))
            finally:
                app.cancel.set()
                # Let the worker reap its child before deleting temporary inputs.
                deadline = time.monotonic() + 10
                while app.busy and time.monotonic() < deadline:
                    root.update()
                    time.sleep(0.02)
                root.destroy()
