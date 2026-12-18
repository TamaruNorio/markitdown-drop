"""Conversion backend. No Tk dependency; never overwrite an existing document."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading


class Cancelled(Exception):
    pass


def python_executable() -> str:
    executable = Path(sys.executable)
    if executable.name.lower() == "pythonw.exe":
        return str(executable.with_name("python.exe"))
    return str(executable)


def convert_file(source: Path, destination: Path | None, cancel: threading.Event,
                 timeout: float = 600) -> Path:
    """Run the installed MarkItDown CLI, then publish without clobbering files."""
    source = source.resolve(strict=True)
    if not source.is_file():
        raise ValueError("ファイルを選択してください。フォルダーは変換できません。")
    if cancel.is_set():
        raise Cancelled()
    folder = destination.resolve() if destination else source.parent
    folder.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".markitdown-", suffix=".md", dir=folder)
    os.close(fd)
    temp = Path(temporary)
    try:
        # File-backed stderr avoids pipe deadlocks and unbounded in-memory logs.
        with tempfile.TemporaryFile() as errors:
            process = subprocess.Popen(
                [python_executable(), "-m", "markitdown", str(source), "-o", str(temp)],
                stdout=subprocess.DEVNULL, stderr=errors,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            import time
            deadline = time.monotonic() + timeout
            try:
                while process.poll() is None:
                    if cancel.wait(0.1):
                        raise Cancelled()
                    if time.monotonic() >= deadline:
                        raise TimeoutError("変換が10分を超えたため停止しました。")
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
                raise RuntimeError(detail or f"MarkItDown終了コード: {process.returncode}")
        # Exclusive creation handles collisions even between concurrent app instances.
        for number in range(1, 100000):
            suffix = "" if number == 1 else f" ({number})"
            target = folder / f"{source.stem}{suffix}.md"
            try:
                output = target.open("xb")
            except FileExistsError:
                continue
            try:
                import shutil
                with output, temp.open("rb") as converted:
                    shutil.copyfileobj(converted, output)
            except BaseException:
                target.unlink(missing_ok=True)
                raise
            return target
        raise RuntimeError("同名ファイルが多すぎます。保存先を変更してください。")
    finally:
        temp.unlink(missing_ok=True)
