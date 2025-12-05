"""
Конфигурация приложения
Загружает переменные окружения из .env файла
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Настройки приложения"""

    # MAX Messenger
    max_bot_token: str
    max_api_base_url: str = "https://platform-api.max.ru"

    # Yandex Sheets
    yandex_sheet_id: str
    yandex_api_token: str
    yandex_sheet_api_url: str = "https://cloud-api.yandex.net/v1/disk/resources"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Глобальный экземпляр настроек
settings = Settings()
