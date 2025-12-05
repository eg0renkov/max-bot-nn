"""
Клиенты для внешних API
"""
from .max_messenger import MaxMessengerClient
from .yandex_sheets import YandexSheetsClient

__all__ = ["MaxMessengerClient", "YandexSheetsClient"]
