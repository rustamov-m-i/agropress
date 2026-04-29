from dataclasses import dataclass


@dataclass
class UserSettings:
    logo_key: str = "matbuot"
    position: str = "bottom-left"
    size_key: str = "medium"
    format_key: str = "original"


class UserSettingsStore:
    def __init__(self) -> None:
        self._settings: dict[int, UserSettings] = {}

    def reset(self, chat_id: int) -> None:
        self._settings.pop(chat_id, None)

    def get(self, chat_id: int) -> UserSettings:
        return self._settings.setdefault(chat_id, UserSettings())

    def set_logo(self, chat_id: int, logo_key: str) -> None:
        self.get(chat_id).logo_key = logo_key

    def set_position(self, chat_id: int, position: str) -> None:
        self.get(chat_id).position = position

    def set_size(self, chat_id: int, size_key: str) -> None:
        self.get(chat_id).size_key = size_key

    def set_format(self, chat_id: int, format_key: str) -> None:
        self.get(chat_id).format_key = format_key
