from aiogram import F, Router
from aiogram.types import Message

from app.keyboards.menus import (
    FORMAT_OPTIONS,
    LOGO_OPTIONS,
    POSITION_OPTIONS,
    format_menu,
    position_menu,
    ready_menu,
)
from app.storage.user_settings import UserSettingsStore


router = Router()
OLD_SIZE_BUTTONS = {"S Kichik", "M O'rta", "L Katta"}


@router.message(F.text.in_(LOGO_OPTIONS.keys()))
async def select_logo(message: Message, user_settings: UserSettingsStore) -> None:
    user_settings.set_logo(message.chat.id, LOGO_OPTIONS[message.text])
    await message.answer("Logotip joylashuvini tanlang:", reply_markup=position_menu())


@router.message(F.text.in_(POSITION_OPTIONS.keys()))
async def select_position(message: Message, user_settings: UserSettingsStore) -> None:
    user_settings.set_position(message.chat.id, POSITION_OPTIONS[message.text])
    await message.answer("Platforma formatini tanlang:", reply_markup=format_menu())


@router.message(F.text.in_(OLD_SIZE_BUTTONS))
async def skip_old_size_buttons(message: Message) -> None:
    await message.answer("Platforma formatini tanlang:", reply_markup=format_menu())


@router.message(F.text.in_(FORMAT_OPTIONS.keys()))
async def select_format(message: Message, user_settings: UserSettingsStore) -> None:
    user_settings.set_format(message.chat.id, FORMAT_OPTIONS[message.text])
    await message.answer("Endi rasm yuboring.", reply_markup=ready_menu())
