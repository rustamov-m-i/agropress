import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.config import load_settings
from app.handlers import image, settings as settings_handlers, start
from app.middlewares.access_control import AccessControlMiddleware
from app.services.cleanup import clear_old_files, ensure_directories
from app.storage.user_settings import UserSettingsStore


async def main() -> None:
    settings = load_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level, logging.INFO))

    ensure_directories(settings.download_dir, settings.output_dir)
    clear_old_files(settings.download_dir)
    clear_old_files(settings.output_dir)

    bot = Bot(settings.bot_token)
    dispatcher = Dispatcher(settings=settings, user_settings=UserSettingsStore())
    dispatcher.message.middleware(AccessControlMiddleware())
    dispatcher.include_router(start.router)
    dispatcher.include_router(settings_handlers.router)
    dispatcher.include_router(image.router)

    await dispatcher.start_polling(bot, allowed_updates=dispatcher.resolve_used_update_types())


def run() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run()
