"""Extract PDF page images in an isolated, cancellable worker process."""
from __future__ import annotations

import json
from pathlib import Path
import sys


def extract_images(source: Path, folder: Path) -> list[dict]:
    from pypdf import PdfReader

    folder.mkdir(parents=True, exist_ok=True)
    pages = []
    with source.open("rb") as stream:
        reader = PdfReader(stream)
        for page_number, page in enumerate(reader.pages, 1):
            files = []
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
            if files:
                pages.append({"page": page_number, "files": files})
    return pages


if __name__ == "__main__":
    source, folder, manifest = map(Path, sys.argv[1:])
    manifest.write_text(json.dumps(extract_images(source, folder)), encoding="utf-8")
