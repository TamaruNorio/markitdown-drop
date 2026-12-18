from pathlib import Path
import re
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import unquote

from PIL import Image
from pypdf import PdfWriter

from converter import Cancelled, convert_file


class PdfImageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name).resolve()
        self.source = self.folder / '写真 # [資料] (test).PDF'
        red = Image.new('RGB', (24, 16), 'red')
        blue = Image.new('RGB', (32, 20), 'blue')
        red.save(self.source, 'PDF', save_all=True, append_images=[blue])
        self.cancel = threading.Event()

    def convert(self, **kwargs):
        return convert_file(self.source, self.folder / 'output', self.cancel,
                            save_images=True, **kwargs)

    def test_images_pages_and_escaped_relative_links(self):
        result = self.convert()
        text = result.read_text(encoding='utf-8')
        self.assertIn('### 1 ページ', text)
        self.assertIn('### 2 ページ', text)
        links = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text)
        self.assertEqual(len(links), 2)
        for link, size in zip(links, [(24, 16), (32, 20)]):
            self.assertNotIn(' ', link)
            with Image.open(result.parent / unquote(link)) as image:
                self.assertEqual(image.size, size)
                self.assertEqual(image.format, 'PNG')

    def test_existing_image_folder_and_markdown_are_preserved(self):
        folder = self.folder / 'output'
        folder.mkdir()
        original = folder / f'{self.source.stem}_images'
        original.mkdir()
        (original / 'keep.txt').write_text('keep', encoding='utf-8')
        result = self.convert()
        self.assertTrue(result.stem.endswith(' (2)'))
        second = self.convert()
        self.assertTrue(second.stem.endswith(' (3)'))
        self.assertEqual((original / 'keep.txt').read_text(), 'keep')
        self.assertTrue((folder / f'{result.stem}_images').is_dir())

    def test_disabled_and_no_images_do_not_create_image_folder(self):
        result = convert_file(self.source, self.folder / 'disabled', self.cancel)
        self.assertNotIn('## PDFの画像', result.read_text(encoding='utf-8'))
        self.assertEqual(len(list(result.parent.iterdir())), 1)
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        writer.write(self.source)
        result = self.convert()
        self.assertEqual(len(list(result.parent.iterdir())), 1)

    def test_failed_image_publication_rolls_back_both_outputs(self):
        with patch('converter.shutil.copyfile', side_effect=OSError('disk full')):
            with self.assertRaisesRegex(OSError, 'disk full'):
                self.convert()
        self.assertEqual(list((self.folder / 'output').iterdir()), [])

    def test_cancel_during_image_publication_rolls_back(self):
        import shutil
        copy = shutil.copyfile
        def cancel_after_copy(source, destination):
            copy(source, destination)
            self.cancel.set()
        with patch('converter.shutil.copyfile', side_effect=cancel_after_copy):
            with self.assertRaises(Cancelled):
                self.convert()
        self.assertEqual(list((self.folder / 'output').iterdir()), [])

    def test_failed_image_extraction_does_not_publish_incomplete_markdown(self):
        from converter import run_process
        def fail_images(arguments, cancel, deadline):
            if arguments[0].endswith('pdf_images.py'):
                raise RuntimeError('image decoding failed')
            return run_process(arguments, cancel, deadline)
        with patch('converter.run_process', side_effect=fail_images):
            with self.assertRaisesRegex(RuntimeError, 'image decoding failed'):
                self.convert()
        self.assertEqual(list((self.folder / 'output').iterdir()), [])
