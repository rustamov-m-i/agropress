from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from app.keyboards.menus import RESET_BUTTON, main_menu
from app.storage.user_settings import UserSettingsStore


router = Router()


@router.message(Command("start"))
@router.message(F.text == RESET_BUTTON)
async def start(message: Message, user_settings: UserSettingsStore) -> None:
    user_settings.reset(message.chat.id)
    await message.answer("Logotip turini tanlang:", reply_markup=main_menu())

