"""Extract PDF page images in an isolated, cancellable worker process."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from contextlib import closing


def save_page_images(page, page_number: int, folder: Path, files: list[str]):
    for image_number, embedded in enumerate(page.images, 1):
        # Never trust image names supplied by the PDF as filesystem paths.
        name = f"page{page_number:02d}_image{image_number:02d}.png"
        picture = embedded.image
        if picture is None:
            raise ValueError(f"ページ {page_number} の画像を読み取れませんでした。")
        if picture.mode not in ("1", "L", "LA", "P", "RGB", "RGBA"):
            picture = picture.convert("RGB")
        picture.save(folder / name, format="PNG")
        files.append(name)


def render_page(source: Path, page_index: int, target: Path):
    """Preserve the visible page when an external image decoder is unavailable."""
    import pypdfium2 as pdfium

    with closing(pdfium.PdfDocument(str(source))) as document:
        with closing(document[page_index]) as page:
            width, height = page.get_size()
            # 144 dpi for ordinary pages; cap unusually large pages at 20 MP.
            scale = min(2.0, (20_000_000 / (width * height)) ** 0.5)
            with closing(page.render(scale=scale)) as bitmap:
                picture = bitmap.to_pil()
                try:
                    picture.save(target, format="PNG")
                finally:
                    picture.close()


def extract_images(source: Path, folder: Path) -> list[dict]:
    from pypdf import PdfReader
    from pypdf.errors import DependencyError

    folder.mkdir(parents=True, exist_ok=True)
    pages = []
    with source.open("rb") as stream:
        reader = PdfReader(stream)
        for page_number, page in enumerate(reader.pages, 1):
            files = []
            fallback = False
            try:
                save_page_images(page, page_number, folder, files)
            except DependencyError:
                # Avoid incomplete image sets and duplicates on the affected page.
                for name in files:
                    (folder / name).unlink()
                name = f"page{page_number:02d}_full.png"
                render_page(source, page_number - 1, folder / name)
                files = [name]
                fallback = True
            if files:
                entry = {"page": page_number, "files": files}
                if fallback:
                    entry["fallback"] = "page_render"
                pages.append(entry)
    return pages


if __name__ == "__main__":
    source, folder, manifest = map(Path, sys.argv[1:])
    manifest.write_text(json.dumps(extract_images(source, folder)), encoding="utf-8")
