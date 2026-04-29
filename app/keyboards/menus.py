from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


RESET_BUTTON = "🔄 Qayta boshlash"

LOGO_OPTIONS = {
    "📰 Matbuot xizmati": "matbuot",
    "🏦 Agrobank": "agrobank",
}

POSITION_OPTIONS = {
    "↙️ Pastki-chap": "bottom-left",
    "↘️ Pastki-o'ng": "bottom-right",
    "↖️ Yuqori-chap": "top-left",
    "↗️ Yuqori-o'ng": "top-right",
    "⏺ Markaz": "center",
}

SIZE_RATIOS = {
    "small": 0.18,
    "medium": 0.25,
    "large": 0.32,
}

FORMAT_OPTIONS = {
    "📌 Original": "original",
    "📺 Telegram Post": "telegram_post",
    "⬜ Telegram Square": "telegram_square",
    "⬜ Instagram Feed": "instagram_feed",
    "📐 Instagram Portrait": "instagram_portrait",
    "📱 Instagram Story": "instagram_story",
    "🖥 Full HD": "full_hd",
    "🗂 Hammasi": "all",
}


def create_keyboard(*rows: list[str]) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=button) for button in row] for row in rows],
        resize_keyboard=True,
    )


def main_menu() -> ReplyKeyboardMarkup:
    return create_keyboard(list(LOGO_OPTIONS.keys()))


def position_menu() -> ReplyKeyboardMarkup:
    return create_keyboard(
        ["↙️ Pastki-chap", "↘️ Pastki-o'ng"],
        ["↖️ Yuqori-chap", "↗️ Yuqori-o'ng"],
        ["⏺ Markaz"],
        [RESET_BUTTON],
    )


def format_menu() -> ReplyKeyboardMarkup:
    return create_keyboard(
        ["📌 Original", "🖥 Full HD"],
        ["📺 Telegram Post", "⬜ Telegram Square"],
        ["⬜ Instagram Feed", "📐 Instagram Portrait"],
        ["📱 Instagram Story", "🗂 Hammasi"],
        [RESET_BUTTON],
    )


def ready_menu() -> ReplyKeyboardMarkup:
    return create_keyboard([RESET_BUTTON])
