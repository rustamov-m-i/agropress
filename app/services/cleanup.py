import logging
import time
from pathlib import Path


def ensure_directories(*directories: Path) -> None:
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def clear_old_files(directory: Path, max_age_seconds: int = 3600) -> int:
    now = time.time()
    removed_count = 0
    if not directory.exists():
        return removed_count

    for path in directory.iterdir():
        if not path.is_file():
            continue
        if now - path.stat().st_mtime <= max_age_seconds:
            continue
        path.unlink(missing_ok=True)
        removed_count += 1

    logging.info("%s ichidan %s ta eski fayl o'chirildi.", directory, removed_count)
    return removed_count


def remove_files(*paths: Path) -> None:
    for path in paths:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            logging.exception("Faylni o'chirishda xatolik: %s", path)

