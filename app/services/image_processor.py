from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Optional

from PIL import Image, ImageOps, UnidentifiedImageError

try:
    from pillow_heif import register_heif_opener
except ImportError:
    register_heif_opener = None

if register_heif_opener:
    register_heif_opener()

LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


class ImageProcessingError(Exception):
    """Raised when a user image cannot be processed safely."""


@dataclass(frozen=True)
class FormatPreset:
    key: str
    title: str
    width: Optional[int] = None
    height: Optional[int] = None

    @property
    def is_original(self) -> bool:
        return not self.width or not self.height


FORMAT_PRESETS = {
    "original": FormatPreset("original", "Original"),
    "telegram_post": FormatPreset("telegram_post", "Telegram Post", 1280, 720),
    "telegram_square": FormatPreset("telegram_square", "Telegram Square", 1080, 1080),
    "instagram_feed": FormatPreset("instagram_feed", "Instagram Feed", 1080, 1080),
    "instagram_portrait": FormatPreset("instagram_portrait", "Instagram Portrait", 1080, 1350),
    "instagram_story": FormatPreset("instagram_story", "Instagram Story", 1080, 1920),
    "full_hd": FormatPreset("full_hd", "Full HD", 1920, 1080),
}

BATCH_FORMAT_KEYS = (
    "original",
    "telegram_post",
    "telegram_square",
    "instagram_feed",
    "instagram_portrait",
    "instagram_story",
    "full_hd",
)


@dataclass(frozen=True)
class LogoRenderOptions:
    logo_path: Path
    position: str
    logo_width_ratio: float
    margin_ratio: float
    max_dimension: int
    max_pixels: int
    jpeg_quality: int
    format_preset: FormatPreset = FORMAT_PRESETS["original"]
    opacity: float = 1.0


@lru_cache(maxsize=16)
def _load_logo(logo_path: str) -> Image.Image:
    return Image.open(logo_path).convert("RGBA")


def _fit_logo(logo: Image.Image, base_image: Image.Image, width_ratio: float) -> Image.Image:
    base_dimension = max(base_image.width, base_image.height)
    logo_width = max(1, int(base_dimension * width_ratio))
    logo_height = max(1, int(logo_width * logo.height / logo.width))
    return logo.resize((logo_width, logo_height), LANCZOS)


def _apply_opacity(logo: Image.Image, opacity: float) -> Image.Image:
    if opacity >= 1:
        return logo

    logo = logo.copy()
    alpha = logo.getchannel("A")
    alpha = alpha.point(lambda pixel: int(pixel * opacity))
    logo.putalpha(alpha)
    return logo


def _logo_position(
    image: Image.Image,
    logo: Image.Image,
    position: str,
    margin_ratio: float,
) -> tuple[int, int]:
    margin_x = int(image.width * margin_ratio)
    margin_y = int(image.height * margin_ratio)

    positions = {
        "bottom-left": (margin_x, image.height - logo.height - margin_y),
        "bottom-right": (image.width - logo.width - margin_x, image.height - logo.height - margin_y),
        "top-left": (margin_x, margin_y),
        "top-right": (image.width - logo.width - margin_x, margin_y),
        "center": ((image.width - logo.width) // 2, (image.height - logo.height) // 2),
    }
    return positions.get(position, positions["bottom-left"])


def _resize_cover(image: Image.Image, width: int, height: int) -> Image.Image:
    scale = max(width / image.width, height / image.height)
    resized_size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
    image = image.resize(resized_size, LANCZOS)

    left = max(0, (image.width - width) // 2)
    top = max(0, (image.height - height) // 2)
    return image.crop((left, top, left + width, top + height))


def _adapt_cover(image: Image.Image, preset: FormatPreset) -> Image.Image:
    if preset.is_original:
        return image

    target_width = preset.width or image.width
    target_height = preset.height or image.height
    return _resize_cover(image, target_width, target_height)


def _has_transparency(image: Image.Image) -> bool:
    if image.mode in ("RGBA", "LA"):
        return True
    return image.mode == "P" and "transparency" in image.info


def _best_output_path(output_path: Path, original_format: Optional[str], keep_alpha: bool) -> Path:
    if keep_alpha:
        return output_path.with_suffix(".png")

    if original_format and original_format.upper() in {"PNG", "BMP", "TIFF"}:
        return output_path.with_suffix(".png")

    if original_format and original_format.upper() in {"JPEG", "JPG"}:
        return output_path.with_suffix(".jpg")

    return output_path.with_suffix(".jpg")


def _save_high_quality(
    image: Image.Image,
    output_path: Path,
    save_as_png: bool,
    jpeg_quality: int,
    icc_profile: Optional[bytes],
) -> None:
    if save_as_png:
        save_kwargs = {"format": "PNG", "optimize": True, "compress_level": 6}
        if icc_profile:
            save_kwargs["icc_profile"] = icc_profile
        image.save(output_path, **save_kwargs)
        return

    image = image.convert("RGB")
    save_kwargs = {
        "format": "JPEG",
        "quality": max(1, min(100, jpeg_quality)),
        "subsampling": 0,
        "optimize": True,
        "progressive": True,
    }
    if icc_profile:
        save_kwargs["icc_profile"] = icc_profile
    image.save(output_path, **save_kwargs)


def add_logo_to_image(input_path: Path, output_path: Path, options: LogoRenderOptions) -> Path:
    Image.MAX_IMAGE_PIXELS = options.max_pixels or None

    try:
        image = Image.open(input_path)
    except Image.DecompressionBombError as exc:
        raise ImageProcessingError("Rasm hajmi juda katta. Iltimos, kichikroq rasm yuboring.") from exc
    except UnidentifiedImageError as exc:
        raise ImageProcessingError("Rasm formati o'qilmadi. Boshqa image format yuboring.") from exc
    except OSError as exc:
        raise ImageProcessingError("Rasm fayli ochilmadi. Fayl buzilmaganini tekshiring.") from exc

    if getattr(image, "is_animated", False):
        image.seek(0)

    original_format = image.format
    icc_profile = image.info.get("icc_profile")
    keep_alpha = _has_transparency(image)

    image = ImageOps.exif_transpose(image)
    if options.max_pixels and image.width * image.height > options.max_pixels:
        raise ImageProcessingError("Rasm hajmi juda katta. Iltimos, kichikroq rasm yuboring.")

    image = image.convert("RGBA")
    if options.max_dimension and max(image.width, image.height) > options.max_dimension:
        image.thumbnail((options.max_dimension, options.max_dimension), LANCZOS)

    image = _adapt_cover(image, options.format_preset)

    logo = _load_logo(str(options.logo_path)).copy()
    logo = _fit_logo(logo, image, options.logo_width_ratio)
    logo = _apply_opacity(logo, options.opacity)

    image.paste(logo, _logo_position(image, logo, options.position, options.margin_ratio), logo)
    output_path = _best_output_path(output_path, original_format, keep_alpha)
    _save_high_quality(image, output_path, output_path.suffix == ".png", options.jpeg_quality, icc_profile)
    return output_path
