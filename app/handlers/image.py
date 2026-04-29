import asyncio
import logging
import uuid
from pathlib import Path
from typing import Optional
from zipfile import ZIP_DEFLATED, ZipFile

from aiogram import Bot, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import FSInputFile, Message

from app.config import Settings
from app.keyboards.menus import SIZE_RATIOS, ready_menu
from app.services.cleanup import remove_files
from app.services.image_processor import (
    BATCH_FORMAT_KEYS,
    FORMAT_PRESETS,
    FormatPreset,
    ImageProcessingError,
    LogoRenderOptions,
    add_logo_to_image,
)
from app.storage.user_settings import UserSettingsStore


SUPPORTED_IMAGE_EXTENSIONS = {
    ".avif",
    ".bmp",
    ".gif",
    ".heic",
    ".heif",
    ".jfif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tif",
    ".tiff",
    ".webp",
}

router = Router()
logger = logging.getLogger(__name__)


def _is_supported_image(message: Message) -> bool:
    if message.photo:
        return True
    if not message.document:
        return False

    mime_type = message.document.mime_type or ""
    if mime_type.startswith("image/"):
        return True

    suffix = Path(message.document.file_name or "").suffix.lower()
    return suffix in SUPPORTED_IMAGE_EXTENSIONS


def _file_identity(message: Message) -> tuple[str, Optional[int]]:
    if message.photo:
        photo = message.photo[-1]
        return photo.file_id, photo.file_size
    return message.document.file_id, message.document.file_size


def _build_options(settings: Settings, logo_path: Path, user_config, preset: FormatPreset) -> LogoRenderOptions:
    return LogoRenderOptions(
        logo_path=logo_path,
        position=user_config.position,
        logo_width_ratio=SIZE_RATIOS.get(user_config.size_key, SIZE_RATIOS["medium"]),
        margin_ratio=settings.logo_margin_ratio,
        max_dimension=settings.max_image_dimension,
        max_pixels=settings.max_image_pixels,
        jpeg_quality=settings.jpeg_quality,
        format_preset=preset,
    )


def _archive_name(preset: FormatPreset, path: Path) -> str:
    if preset.is_original:
        return f"original{path.suffix}"
    return f"{preset.key}_{preset.width}x{preset.height}{path.suffix}"


def _write_archive(archive_path: Path, items: list[tuple[FormatPreset, Path]]) -> None:
    with ZipFile(archive_path, "w", ZIP_DEFLATED) as archive:
        for preset, path in items:
            archive.write(path, arcname=_archive_name(preset, path))


@router.message(_is_supported_image)
async def handle_image(
    message: Message,
    bot: Bot,
    settings: Settings,
    user_settings: UserSettingsStore,
) -> None:
    file_id, file_size = _file_identity(message)
    if settings.max_upload_bytes and file_size and file_size > settings.max_upload_bytes:
        max_mb = settings.max_upload_bytes // (1024 * 1024)
        await message.answer(f"Rasm juda katta. {max_mb} MB gacha bo'lgan image fayl yuboring.")
        return

    waiting = await message.answer("⏳ Iltimos kuting...")
    unique_id = uuid.uuid4().hex
    original_path = settings.download_dir / f"{unique_id}_original"
    output_path = settings.output_dir / f"{unique_id}_output"
    processed_path: Optional[Path] = None
    archive_path: Optional[Path] = None
    batch_outputs: list[tuple[FormatPreset, Path]] = []

    try:
        file_info = await bot.get_file(file_id)
        await bot.download(file_info, destination=original_path)

        user_config = user_settings.get(message.chat.id)
        logo_path = settings.logo_path(user_config.logo_key)
        if not logo_path.exists():
            await waiting.edit_text("Tanlangan logotip fayli topilmadi. Admin bilan bog'laning.")
            return

        if user_config.format_key == "all":
            for format_key in BATCH_FORMAT_KEYS:
                preset = FORMAT_PRESETS[format_key]
                options = _build_options(settings, logo_path, user_config, preset)
                batch_output_base = settings.output_dir / f"{unique_id}_{format_key}"
                batch_output = await asyncio.to_thread(
                    add_logo_to_image,
                    original_path,
                    batch_output_base,
                    options,
                )
                batch_outputs.append((preset, batch_output))

            archive_path = settings.output_dir / f"{unique_id}_formats.zip"
            await asyncio.to_thread(_write_archive, archive_path, batch_outputs)

            if settings.max_upload_bytes and archive_path.stat().st_size > settings.max_upload_bytes:
                await waiting.edit_text("ZIP katta chiqdi. Formatlarni alohida yuboryapman...")
                for preset, path in batch_outputs:
                    await bot.send_document(
                        message.chat.id,
                        FSInputFile(path),
                        caption=f"✅ {preset.title}",
                        reply_markup=ready_menu(),
                    )
            else:
                await bot.send_document(
                    message.chat.id,
                    FSInputFile(archive_path, filename="agro_press_formats.zip"),
                    caption="✅ Barcha formatlar tayyor!",
                    reply_markup=ready_menu(),
                )
            await waiting.delete()
            return

        preset = FORMAT_PRESETS.get(user_config.format_key, FORMAT_PRESETS["original"])
        options = _build_options(settings, logo_path, user_config, preset)
        processed_path = await asyncio.to_thread(add_logo_to_image, original_path, output_path, options)

        await bot.send_document(
            message.chat.id,
            FSInputFile(processed_path),
            caption=f"✅ Tayyor! {preset.title}",
            reply_markup=ready_menu(),
        )
        await waiting.delete()
    except ImageProcessingError as exc:
        logger.warning("Image processing failed for chat_id=%s: %s", message.chat.id, exc)
        await waiting.edit_text(f"❌ {exc}")
    except TelegramAPIError as exc:
        logger.exception("Telegram API error while processing chat_id=%s", message.chat.id)
        await waiting.edit_text(
            "❌ Telegram orqali faylni olish yoki yuborishda xatolik bo'ldi. "
            "Rasmni file/document sifatida qayta yuboring."
        )
    except Exception:
        logger.exception("Unexpected error while processing chat_id=%s", message.chat.id)
        await waiting.edit_text("❌ Kutilmagan xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")
        raise
    finally:
        cleanup_paths = [original_path]
        if processed_path:
            cleanup_paths.append(processed_path)
        if archive_path:
            cleanup_paths.append(archive_path)
        cleanup_paths.extend(path for _, path in batch_outputs)
        remove_files(*cleanup_paths)


@router.message(lambda message: bool(message.document))
async def unsupported_document(message: Message) -> None:
    await message.answer(
        "Bu fayl image sifatida o'qilmadi. JPG, PNG, WEBP, HEIC/HEIF, BMP yoki TIFF rasm yuboring."
    )
