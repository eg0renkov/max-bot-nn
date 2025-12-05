"""
Клиент для работы с API мессенджера МАХ
Реализация на основе официальной документации https://dev.max.ru/docs-api
"""
import httpx
from typing import Optional, List, Dict, Any
import logging
from models import (
    Keyboard, Button, MaxButton, MaxInlineKeyboard,
    MaxAttachment, MaxMessageRequest, ButtonType
)

logger = logging.getLogger(__name__)


class MaxMessengerClient:
    """
    Клиент для API мессенджера МАХ

    API базовый URL: https://platform-api.max.ru
    Документация: https://dev.max.ru/docs-api
    """

    def __init__(self, token: str, base_url: str = "https://platform-api.max.ru"):
        """
        Инициализация клиента

        Args:
            token: Токен бота
            base_url: Базовый URL API мессенджера (по умолчанию: https://platform-api.max.ru)
        """
        self.token = token
        self.base_url = base_url
        # API МАХ использует просто токен в заголовке Authorization
        self.headers = {
            "Authorization": self.token,
            "Content-Type": "application/json"
        }

    async def get_me(self) -> Optional[Dict[str, Any]]:
        """
        Получить информацию о боте

        GET /me

        Returns:
            Словарь с информацией о боте или None при ошибке
        """
        try:
            url = f"{self.base_url}/me"

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()

                data = response.json()
                logger.info(f"Информация о боте получена: {data.get('name')}")
                return data

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при получении информации о боте: {e}")
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return None

    async def send_message(
        self,
        user_id: str,
        text: str,
        keyboard: Optional[Keyboard] = None,
        chat_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Отправить текстовое сообщение пользователю

        POST /messages

        Args:
            user_id: ID пользователя (или используйте chat_id)
            text: Текст сообщения
            keyboard: Клавиатура с кнопками (опционально)
            chat_id: ID чата (альтернатива user_id)

        Returns:
            Данные отправленного сообщения или None при ошибке
        """
        try:
            url = f"{self.base_url}/messages"

            # Формируем payload по формату API МАХ
            payload: Dict[str, Any] = {
                "text": text
            }

            # Указываем либо user_id, либо chat_id
            if chat_id:
                payload["chat_id"] = chat_id
            else:
                payload["user_id"] = user_id

            # Добавляем inline клавиатуру если есть
            if keyboard:
                # Преобразуем старый формат в новый формат API МАХ
                max_buttons = []
                for row in keyboard.buttons:
                    max_row = []
                    for btn in row:
                        max_row.append({
                            "type": "callback",
                            "text": btn.text,
                            "payload": btn.callback_data
                        })
                    max_buttons.append(max_row)

                # Добавляем как attachment
                payload["attachments"] = [
                    {
                        "type": "inline_keyboard",
                        "payload": {
                            "buttons": max_buttons
                        }
                    }
                ]

            logger.debug(f"Отправка сообщения: {payload}")

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()

                result = response.json()
                logger.info(f"Сообщение отправлено пользователю {user_id}")
                return result

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при отправке сообщения: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Ответ сервера: {e.response.text}")
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return None

    async def send_message_with_max_keyboard(
        self,
        user_id: str,
        text: str,
        keyboard: MaxInlineKeyboard,
        chat_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Отправить сообщение с клавиатурой в новом формате API МАХ

        POST /messages

        Args:
            user_id: ID пользователя
            text: Текст сообщения
            keyboard: Inline клавиатура в формате MaxInlineKeyboard
            chat_id: ID чата (опционально)

        Returns:
            Данные отправленного сообщения или None при ошибке
        """
        try:
            url = f"{self.base_url}/messages"

            payload: Dict[str, Any] = {
                "text": text
            }

            if chat_id:
                payload["chat_id"] = chat_id
            else:
                payload["user_id"] = user_id

            # Преобразуем MaxInlineKeyboard в формат API
            max_buttons = [
                [btn.model_dump(exclude_none=True) for btn in row]
                for row in keyboard.buttons
            ]

            payload["attachments"] = [
                {
                    "type": "inline_keyboard",
                    "payload": {
                        "buttons": max_buttons
                    }
                }
            ]

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()

                result = response.json()
                logger.info(f"Сообщение с MAX клавиатурой отправлено")
                return result

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при отправке сообщения: {e}")
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return None

    async def answer_callback(
        self,
        callback_id: str,
        text: Optional[str] = None,
        show_alert: bool = False
    ) -> bool:
        """
        Ответить на callback от кнопки

        POST /answers

        Args:
            callback_id: ID callback запроса
            text: Текст уведомления (опционально)
            show_alert: Показать как alert вместо уведомления

        Returns:
            True если ответ отправлен успешно
        """
        try:
            url = f"{self.base_url}/answers"

            payload = {
                "callback_id": callback_id
            }

            if text:
                payload["text"] = text
            if show_alert:
                payload["show_alert"] = show_alert

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()

                logger.info(f"Callback {callback_id} обработан")
                return True

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при ответе на callback: {e}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return False

    async def get_updates(self, offset: Optional[int] = None, limit: int = 100) -> Optional[List[Dict]]:
        """
        Получить обновления (long polling)

        GET /updates

        Args:
            offset: Смещение для получения обновлений
            limit: Максимальное количество обновлений

        Returns:
            Список обновлений или None при ошибке
        """
        try:
            url = f"{self.base_url}/updates"

            params = {"limit": limit}
            if offset is not None:
                params["offset"] = offset

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=30.0  # Увеличенный таймаут для long polling
                )
                response.raise_for_status()

                data = response.json()
                logger.debug(f"Получено {len(data)} обновлений")
                return data

        except httpx.HTTPError as e:
            logger.error(f"Ошибка при получении обновлений: {e}")
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return None

    def create_keyboard(self, buttons: List[List[tuple]]) -> Keyboard:
        """
        Создать клавиатуру из списка кнопок (старый формат для совместимости)

        Args:
            buttons: Список рядов кнопок, каждая кнопка - tuple (text, callback_data)

        Returns:
            Объект Keyboard

        Example:
            keyboard = client.create_keyboard([
                [("Кнопка 1", "btn_1"), ("Кнопка 2", "btn_2")],
                [("Кнопка 3", "btn_3")]
            ])
        """
        keyboard_buttons = [
            [Button(text=text, callback_data=data) for text, data in row]
            for row in buttons
        ]
        return Keyboard(buttons=keyboard_buttons)

    def create_max_keyboard(self, buttons: List[List[tuple]]) -> MaxInlineKeyboard:
        """
        Создать клавиатуру в формате API МАХ

        Args:
            buttons: Список рядов кнопок, каждая кнопка - tuple (text, callback_data)

        Returns:
            Объект MaxInlineKeyboard

        Example:
            keyboard = client.create_max_keyboard([
                [("Кнопка 1", "btn_1"), ("Кнопка 2", "btn_2")],
                [("Кнопка 3", "btn_3")]
            ])
        """
        max_buttons = [
            [
                MaxButton(
                    type=ButtonType.CALLBACK,
                    text=text,
                    payload=callback_data
                )
                for text, callback_data in row
            ]
            for row in buttons
        ]
        return MaxInlineKeyboard(buttons=max_buttons)
