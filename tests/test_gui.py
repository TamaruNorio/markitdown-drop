"""Integration checks for Tk queue updates and native D&D path parsing."""
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tkinterdnd2 import TkinterDnD
from app import Application, create_root


class GuiTests(unittest.TestCase):
    def test_native_library_failure_falls_back_to_file_picker(self):
        with patch.object(TkinterDnD, 'require', side_effect=RuntimeError('Unavailable')):
            root, drag_drop = create_root()
            try:
                root.withdraw()
                self.assertFalse(drag_drop)
                app = Application(root, drag_drop)
                self.assertTrue(app.add_button.winfo_exists())
            finally:
                root.destroy()

    def test_drop_batch_and_progress(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            files = [folder / '日本語 空白.html', folder / 'another.html']
            for path in files:
                path.write_text('<h1>Example</h1>', encoding='utf-8')
            from PIL import Image
            pdf = folder / '写真.pdf'
            Image.new('RGB', (20, 10), 'green').save(pdf, 'PDF')
            files.append(pdf)
            root, drag_drop = create_root()
            root.withdraw()
            app = Application(root, drag_drop)
            try:
                self.assertTrue(drag_drop, 'native D&D must load on the tested Windows platforms')
                data = root.tk.call('format', '%s', root.tk.call('list', *(str(p) for p in files)))
                app.on_drop(SimpleNamespace(data=data))
                app.on_drop(SimpleNamespace(data=data))
                self.assertEqual(len(app.paths), 3, 'duplicate drops must be ignored')
                self.assertTrue(app.save_images.get())
                app.start()
                self.assertIn('disabled', app.images_check.state())
                deadline = time.monotonic() + 60
                while app.busy and time.monotonic() < deadline:
                    root.update()
                    time.sleep(0.02)
                self.assertFalse(app.busy)
                self.assertEqual(len(app.outputs), 3)
                self.assertEqual(float(app.progress['value']), 3)
                self.assertIn('成功 3 件', app.status.get())
                self.assertTrue(all(path.exists() for path in app.outputs.values()))
                self.assertTrue((folder / '写真_images' / 'page01_image01.png').exists())
            finally:
                app.cancel.set()
                # Let the worker reap its child before deleting temporary inputs.
                deadline = time.monotonic() + 10
                while app.busy and time.monotonic() < deadline:
                    root.update()
                    time.sleep(0.02)
                root.destroy()
