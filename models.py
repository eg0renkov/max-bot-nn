"""
Pydantic модели для валидации данных
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class UserCategory(str, Enum):
    """Категория пользователя"""
    VETERAN = "Ветеран/участник СВО"
    SPOUSE = "Супруг"
    CHILD = "Ребенок"
    PARENT = "Родитель"


class EventType(str, Enum):
    """Тип мероприятия"""
    CONCERT = "Концерт"
    EXHIBITION = "Выставка"
    MUSEUM = "Музей"


class State(str, Enum):
    """FSM состояния"""
    START = "START"
    RELATIVE_TYPE = "RELATIVE_TYPE"
    FIO = "FIO"
    DOB = "DOB"
    PHONE = "PHONE"
    EVENT = "EVENT"
    WISHES = "WISHES"


class UserData(BaseModel):
    """Данные пользователя для сохранения"""
    user_id: str
    category: Optional[UserCategory] = None
    fio: Optional[str] = None
    dob: Optional[str] = None
    phone: Optional[str] = None
    event: Optional[EventType] = None
    wishes: Optional[str] = None
    created_at: datetime = datetime.now()

    def to_sheet_row(self) -> List[str]:
        """Преобразует данные в строку для Яндекс.Таблицы"""
        return [
            self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            self.category.value if self.category else "",
            self.fio or "",
            self.dob or "",
            self.phone or "",
            self.event.value if self.event else "",
            self.wishes or ""
        ]


class UserState(BaseModel):
    """Состояние пользователя в FSM"""
    user_id: str
    state: State
    data: UserData


class IncomingMessage(BaseModel):
    """Входящее сообщение от мессенджера"""
    message_id: str
    user_id: str
    text: Optional[str] = None
    callback_data: Optional[str] = None
    timestamp: datetime = datetime.now()


class ButtonType(str, Enum):
    """Типы кнопок в API МАХ"""
    CALLBACK = "callback"
    LINK = "link"
    REQUEST_CONTACT = "request_contact"
    REQUEST_GEO_LOCATION = "request_geo_location"
    OPEN_APP = "open_app"
    MESSAGE = "message"


class MaxButton(BaseModel):
    """Модель кнопки для API МАХ"""
    type: ButtonType
    text: str
    payload: Optional[str] = None  # для callback - данные, для link - URL
    url: Optional[str] = None  # альтернативное поле для link


class MaxInlineKeyboard(BaseModel):
    """Inline клавиатура для API МАХ"""
    buttons: List[List[MaxButton]]

    class Config:
        json_schema_extra = {
            "example": {
                "buttons": [
                    [
                        {"type": "callback", "text": "Кнопка 1", "payload": "btn_1"},
                        {"type": "callback", "text": "Кнопка 2", "payload": "btn_2"}
                    ]
                ]
            }
        }


class MaxAttachment(BaseModel):
    """Вложение в сообщение API МАХ"""
    type: str  # "inline_keyboard", "image", "file" и т.д.
    payload: dict  # содержимое вложения


class MaxMessageRequest(BaseModel):
    """Запрос на отправку сообщения через API МАХ"""
    chat_id: Optional[str] = None
    user_id: Optional[str] = None
    text: str
    attachments: Optional[List[MaxAttachment]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "text": "Привет!",
                "attachments": [
                    {
                        "type": "inline_keyboard",
                        "payload": {
                            "buttons": [
                                [{"type": "callback", "text": "Кнопка", "payload": "data"}]
                            ]
                        }
                    }
                ]
            }
        }


class MaxWebhookMessage(BaseModel):
    """Входящее сообщение от API МАХ через вебхук"""
    event_type: str  # "message", "message_callback", "message_edited" и т.д.
    timestamp: int
    payload: dict  # содержит данные события


class MaxCallback(BaseModel):
    """Callback от нажатия на кнопку"""
    callback_id: str
    user_id: str
    payload: str  # данные из кнопки
    message_id: Optional[str] = None


# Для обратной совместимости со старым кодом
class Button(BaseModel):
    """Модель кнопки для клавиатуры (устарела, используйте MaxButton)"""
    text: str
    callback_data: str


class Keyboard(BaseModel):
    """Модель клавиатуры с кнопками (устарела, используйте MaxInlineKeyboard)"""
    buttons: List[List[Button]]
    inline: bool = True
