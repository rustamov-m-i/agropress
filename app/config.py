import logging
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
LOGO_DIR = ASSETS_DIR / "logos"


def _get_int(name: str, default: int, minimum: int = 0) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    try:
        value = int(raw_value)
    except ValueError:
        logging.warning("%s noto'g'ri integer qiymatga ega: %s", name, raw_value)
        return default
    return max(minimum, value)


def _parse_admin_ids(raw_value: str) -> tuple[int, ...]:
    ids: list[int] = []
    for value in raw_value.split(","):
        value = value.strip()
        if not value:
            continue
        try:
            ids.append(int(value))
        except ValueError:
            logging.warning("ADMIN_IDS ichida noto'g'ri qiymat bor: %s", value)
    return tuple(ids)


@dataclass(frozen=True)
class Settings:
    bot_token: str
    download_dir: Path
    output_dir: Path
    logo_paths: dict[str, Path]
    admin_ids: tuple[int, ...]
    max_image_dimension: int = 0
    max_upload_bytes: int = 50 * 1024 * 1024
    max_image_pixels: int = 150_000_000
    jpeg_quality: int = 95
    logo_margin_ratio: float = 0.05
    log_level: str = "INFO"

    def logo_path(self, logo_key: str) -> Path:
        return self.logo_paths.get(logo_key, self.logo_paths["matbuot"])


def load_settings() -> Settings:
    load_dotenv(BASE_DIR / ".env")

    token = os.getenv("BOT_TOKEN") or os.getenv("TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN .env faylida ko'rsatilmagan.")

    return Settings(
        bot_token=token,
        download_dir=BASE_DIR / "downloads",
        output_dir=BASE_DIR / "outputs",
        logo_paths={
            "matbuot": LOGO_DIR / "matbuot.png",
            "agrobank": LOGO_DIR / "agrobank.png",
        },
        admin_ids=_parse_admin_ids(os.getenv("ADMIN_IDS", "")),
        max_image_dimension=_get_int("MAX_OUTPUT_DIMENSION", 0),
        max_upload_bytes=_get_int("MAX_UPLOAD_MB", 50) * 1024 * 1024,
        max_image_pixels=_get_int("MAX_IMAGE_PIXELS", 150_000_000),
        jpeg_quality=_get_int("JPEG_QUALITY", 95, minimum=1),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
