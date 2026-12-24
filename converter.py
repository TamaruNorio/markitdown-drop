"""Conversion backend. No Tk dependency; never overwrite an existing document."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import quote


class Cancelled(Exception):
    pass


def python_executable() -> str:
    executable = Path(sys.executable)
    if executable.name.lower() == "pythonw.exe":
        return str(executable.with_name("python.exe"))
    return str(executable)


def run_process(arguments: list[str], cancel: threading.Event, deadline: float):
    """Keep both conversion and image extraction interruptible."""
    if cancel.is_set():
        raise Cancelled()
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(
            [python_executable(), *arguments],
            stdout=subprocess.DEVNULL, stderr=errors,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        try:
            while process.poll() is None:
                if cancel.wait(0.1):
                    raise Cancelled()
                if time.monotonic() >= deadline:
                    raise TimeoutError("変換の制限時間を超えたため停止しました。")
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
        if cancel.is_set():
            raise Cancelled()
        if process.returncode:
            errors.seek(0, os.SEEK_END)
            errors.seek(max(0, errors.tell() - 12000))
            detail = errors.read().decode("utf-8", errors="replace").strip()
            raise RuntimeError(detail or f"変換終了コード: {process.returncode}")


def image_markdown(pages: list[dict], folder_name: str) -> str:
    if not pages:
        return ""
    lines = ["", "", "## PDFの画像", "",
             "PDFから抽出した画像をページごとに掲載しています（本文中の配置順とは異なる場合があります）。", ""]
    for page in pages:
        lines.extend([f"### {page['page']} ページ", ""])
        if page.get("fallback") == "page_render":
            lines.extend(["画像の個別抽出に必要なデコーダーを利用できないため、このページ全体を画像として保存しました（OCRではありません）。", ""])
        for number, name in enumerate(page["files"], 1):
            link = quote(f"{folder_name}/{name}", safe="/")
            lines.extend([f"![{page['page']}ページ・画像{number}]({link})", ""])
    return "\n".join(lines)


def publish(temp: Path, images: Path, pages: list[dict], folder: Path,
            stem: str, cancel: threading.Event) -> Path:
    """Reserve both names exclusively; roll back only files created by this call."""
    for number in range(1, 100000):
        if cancel.is_set():
            raise Cancelled()
        suffix = "" if number == 1 else f" ({number})"
        target = folder / f"{stem}{suffix}.md"
        image_folder = folder / f"{target.stem}_images"
        try:
            output = target.open("xb")
        except FileExistsError:
            continue
        reserved_images = False
        try:
            if pages:
                try:
                    image_folder.mkdir()
                    reserved_images = True
                except FileExistsError:
                    output.close()
                    target.unlink()
                    continue
            with output:
                for page in pages:
                    for name in page["files"]:
                        if cancel.is_set():
                            raise Cancelled()
                        shutil.copyfile(images / name, image_folder / name)
                if cancel.is_set():
                    raise Cancelled()
                with temp.open("rb") as converted:
                    shutil.copyfileobj(converted, output)
                output.write(image_markdown(pages, image_folder.name).encode("utf-8"))
            return target
        except BaseException:
            output.close()
            target.unlink(missing_ok=True)
            if reserved_images:
                shutil.rmtree(image_folder)
            raise
    raise RuntimeError("同名ファイルが多すぎます。保存先を変更してください。")


def convert_file(source: Path, destination: Path | None, cancel: threading.Event,
                 timeout: float = 600, save_images: bool = False) -> Path:
    source = source.resolve(strict=True)
    if not source.is_file():
        raise ValueError("ファイルを選択してください。フォルダーは変換できません。")
    if cancel.is_set():
        raise Cancelled()
    folder = destination.resolve() if destination else source.parent
    folder.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout
    with tempfile.TemporaryDirectory(prefix=".markitdown-", dir=folder) as staging:
        stage = Path(staging)
        temp = stage / "converted.md"
        images = stage / "images"
        pages = []
        run_process(["-m", "markitdown", str(source), "-o", str(temp)], cancel, deadline)
        if save_images and source.suffix.lower() == ".pdf":
            manifest = stage / "images.json"
            run_process([str(Path(__file__).with_name("pdf_images.py")), str(source),
                         str(images), str(manifest)], cancel, deadline)
            pages = json.loads(manifest.read_text(encoding="utf-8"))
        return publish(temp, images, pages, folder, source.stem, cancel)
