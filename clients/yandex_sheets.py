"""
Клиент для работы с Яндекс.Таблицами через API
Сохраняет данные заявок в таблицу (Excel файл на Яндекс.Диске)
"""
import httpx
from typing import List
import logging
import io
from openpyxl import load_workbook, Workbook
from datetime import datetime

logger = logging.getLogger(__name__)


class YandexSheetsClient:
    """Клиент для работы с Яндекс.Таблицами (Excel на Яндекс.Диске)"""

    def __init__(self, api_token: str, sheet_id: str, api_url: str = "https://cloud-api.yandex.net/v1/disk/resources"):
        """
        Инициализация клиента

        Args:
            api_token: OAuth токен для API Яндекс.Диска
            sheet_id: Путь к файлу на диске (например: /таблица.xlsx)
            api_url: Базовый URL API
        """
        self.api_token = api_token
        self.sheet_id = sheet_id  # Это путь к файлу на диске
        self.api_url = api_url
        self.headers = {
            "Authorization": f"OAuth {api_token}",
            "Content-Type": "application/json"
        }

    async def append_row(self, row_data: List[str]) -> bool:
        """
        Добавить новую строку в таблицу

        Args:
            row_data: Список значений для столбцов
                [дата, категория, ФИО, дата_рождения, телефон, мероприятие, пожелания]

        Returns:
            True если строка добавлена успешно
        """
        try:
            logger.info(f"Добавление строки в таблицу: {row_data}")

            # Шаг 1: Получить ссылку для скачивания файла
            download_url = await self._get_download_url()
            if not download_url:
                logger.error("Не удалось получить ссылку для скачивания")
                return False

            # Шаг 2: Скачать файл Excel
            file_content = await self._download_file(download_url)
            if not file_content:
                logger.error("Не удалось скачать файл")
                return False

            # Шаг 3: Открыть Excel файл
            try:
                wb = load_workbook(io.BytesIO(file_content))
                ws = wb.active
            except Exception as e:
                logger.error(f"Ошибка при открытии Excel файла: {e}")
                # Попробуем создать новый файл с заголовками
                wb = Workbook()
                ws = wb.active
                # Добавляем заголовки
                headers = ["Дата и время", "Категория", "ФИО", "Дата рождения", "Телефон", "Мероприятие", "Пожелания"]
                ws.append(headers)

            # Шаг 4: Добавить новую строку
            ws.append(row_data)

            # Шаг 5: Сохранить файл в память
            output = io.BytesIO()
            wb.save(output)
            output.seek(0)

            # Шаг 6: Получить ссылку для загрузки
            upload_url = await self._get_upload_url()
            if not upload_url:
                logger.error("Не удалось получить ссылку для загрузки")
                return False

            # Шаг 7: Загрузить обновленный файл
            success = await self._upload_file(upload_url, output.getvalue())

            if success:
                logger.info(f"Строка успешно добавлена в таблицу")
                return True
            else:
                logger.error("Не удалось загрузить обновленный файл")
                return False

        except Exception as e:
            logger.error(f"Ошибка при добавлении строки: {e}", exc_info=True)
            return False

    async def _get_download_url(self) -> str:
        """Получить ссылку для скачивания файла"""
        try:
            url = f"{self.api_url}/download"
            params = {"path": self.sheet_id}

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=10.0
                )
                response.raise_for_status()

                data = response.json()
                download_url = data.get("href")
                logger.debug(f"Получена ссылка для скачивания: {download_url}")
                return download_url

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при получении ссылки для скачивания: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Ответ сервера: {e.response.text}")
            return None

    async def _download_file(self, download_url: str) -> bytes:
        """Скачать файл по ссылке"""
        try:
            async with httpx.AsyncClient(follow_redirects=True) as client:
                response = await client.get(download_url, timeout=30.0)
                response.raise_for_status()

                logger.debug(f"Файл скачан, размер: {len(response.content)} байт")
                return response.content

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при скачивании файла: {e}")
            return None

    async def _get_upload_url(self) -> str:
        """Получить ссылку для загрузки файла"""
        try:
            url = f"{self.api_url}/upload"
            params = {
                "path": self.sheet_id,
                "overwrite": "true"  # Перезаписать существующий файл
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=10.0
                )
                response.raise_for_status()

                data = response.json()
                upload_url = data.get("href")
                logger.debug(f"Получена ссылка для загрузки: {upload_url}")
                return upload_url

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при получении ссылки для загрузки: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Ответ сервера: {e.response.text}")
            return None

    async def _upload_file(self, upload_url: str, file_content: bytes) -> bool:
        """Загрузить файл по ссылке"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    upload_url,
                    content=file_content,
                    timeout=30.0
                )
                response.raise_for_status()

                logger.debug("Файл успешно загружен")
                return True

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при загрузке файла: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Ответ сервера: {e.response.text}")
            return False

    async def get_sheet_info(self) -> dict:
        """
        Получить информацию о таблице

        Returns:
            Словарь с метаданными таблицы
        """
        try:
            url = f"{self.api_url}"
            params = {"path": self.sheet_id}

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=10.0
                )
                response.raise_for_status()

                data = response.json()
                logger.info(f"Получена информация о таблице {self.sheet_id}")
                return data

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при получении информации о таблице: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Ответ сервера: {e.response.text}")
            return {}
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return {}

    async def create_headers_if_needed(self) -> bool:
        """
        Создать заголовки таблицы, если их нет
        Эта функция уже включена в append_row для новых файлов

        Returns:
            True если заголовки созданы или уже существуют
        """
        # Заголовки создаются автоматически в append_row если файл новый
        return True
