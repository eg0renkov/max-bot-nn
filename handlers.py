"""
Обработчики состояний FSM
Каждый обработчик отвечает за свое состояние в диалоге
"""
import logging
from typing import Optional
from models import State, UserCategory, EventType
from states import state_manager
from clients import MaxMessengerClient, YandexSheetsClient

logger = logging.getLogger(__name__)


class BotHandlers:
    """Обработчики сообщений бота"""

    def __init__(
        self,
        messenger_client: MaxMessengerClient,
        sheets_client: YandexSheetsClient
    ):
        self.messenger = messenger_client
        self.sheets = sheets_client

    async def handle_message(self, user_id: str, text: str, callback_data: Optional[str] = None):
        """
        Главный обработчик входящих сообщений
        Определяет текущее состояние и вызывает соответствующий обработчик
        """
        current_state = state_manager.get_state(user_id)

        logger.info(f"Пользователь {user_id}, состояние: {current_state}, текст: {text}, callback: {callback_data}")

        # Обработка команды /start
        if text and text.lower() in ["/start", "start", "начать"]:
            await self.handle_start(user_id)
            return

        # Маршрутизация по состояниям
        if current_state == State.START:
            await self.handle_start_response(user_id, callback_data)
        elif current_state == State.RELATIVE_TYPE:
            await self.handle_relative_type(user_id, callback_data)
        elif current_state == State.FIO:
            await self.handle_fio(user_id, text)
        elif current_state == State.DOB:
            await self.handle_dob(user_id, text)
        elif current_state == State.PHONE:
            await self.handle_phone(user_id, text)
        elif current_state == State.EVENT:
            await self.handle_event(user_id, callback_data)
        elif current_state == State.WISHES:
            await self.handle_wishes(user_id, text)

    async def handle_start(self, user_id: str):
        """
        Обработчик состояния START
        Приветствие и выбор категории
        """
        state_manager.set_state(user_id, State.START)

        text = (
            "Добро пожаловать! 👋\n\n"
            "Этот бот поможет вам зарегистрироваться на мероприятия.\n\n"
            "Пожалуйста, выберите вашу категорию:"
        )

        keyboard = self.messenger.create_keyboard([
            [("Ветеран/участник СВО", "category_veteran")],
            [("Родственник участника СВО", "category_relative")]
        ])

        await self.messenger.send_message(user_id, text, keyboard)

    async def handle_start_response(self, user_id: str, callback_data: Optional[str]):
        """Обработка ответа на состояние START"""
        if not callback_data:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, выберите категорию с помощью кнопок."
            )
            return

        if callback_data == "category_veteran":
            # Ветеран - сразу переходим к ФИО
            state_manager.update_data(user_id, category=UserCategory.VETERAN)
            await self.ask_fio(user_id)

        elif callback_data == "category_relative":
            # Родственник - нужно уточнить степень родства
            state_manager.set_state(user_id, State.RELATIVE_TYPE)
            await self.ask_relative_type(user_id)

    async def ask_relative_type(self, user_id: str):
        """Запросить тип родства"""
        text = "Укажите вашу степень родства с участником СВО:"

        keyboard = self.messenger.create_keyboard([
            [("Супруг/Супруга", "relative_spouse")],
            [("Сын/Дочь", "relative_child")],
            [("Родитель", "relative_parent")]
        ])

        await self.messenger.send_message(user_id, text, keyboard)

    async def handle_relative_type(self, user_id: str, callback_data: Optional[str]):
        """Обработка выбора типа родства"""
        if not callback_data:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, выберите степень родства с помощью кнопок."
            )
            return

        if callback_data == "relative_spouse":
            state_manager.update_data(user_id, category=UserCategory.SPOUSE)
            await self.ask_fio(user_id)

        elif callback_data == "relative_child":
            state_manager.update_data(user_id, category=UserCategory.CHILD)
            await self.ask_fio(user_id)

        elif callback_data == "relative_parent":
            # Родители не могут воспользоваться услугой
            await self.messenger.send_message(
                user_id,
                "К сожалению, вы не можете воспользоваться услугой."
            )
            # Сбрасываем состояние
            state_manager.reset_user(user_id)

    async def ask_fio(self, user_id: str):
        """Запросить ФИО"""
        state_manager.set_state(user_id, State.FIO)
        await self.messenger.send_message(
            user_id,
            "Пожалуйста, введите ваше ФИО (Фамилия Имя Отчество):"
        )

    async def handle_fio(self, user_id: str, text: str):
        """Обработка ввода ФИО"""
        if not text or len(text.strip()) < 3:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, введите корректное ФИО."
            )
            return

        # Сохраняем ФИО
        state_manager.update_data(user_id, fio=text.strip())

        # Переходим к дате рождения
        state_manager.set_state(user_id, State.DOB)
        await self.messenger.send_message(
            user_id,
            "Введите дату рождения (например: 01.01.1990):"
        )

    async def handle_dob(self, user_id: str, text: str):
        """Обработка ввода даты рождения"""
        if not text or len(text.strip()) < 8:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, введите корректную дату рождения."
            )
            return

        # Сохраняем дату рождения
        state_manager.update_data(user_id, dob=text.strip())

        # Переходим к телефону
        state_manager.set_state(user_id, State.PHONE)
        await self.messenger.send_message(
            user_id,
            "Введите контактный телефон (например: +7 900 123-45-67):"
        )

    async def handle_phone(self, user_id: str, text: str):
        """Обработка ввода телефона"""
        if not text or len(text.strip()) < 10:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, введите корректный номер телефона."
            )
            return

        # Сохраняем телефон
        state_manager.update_data(user_id, phone=text.strip())

        # Переходим к выбору мероприятия
        state_manager.set_state(user_id, State.EVENT)
        await self.ask_event(user_id)

    async def ask_event(self, user_id: str):
        """Запросить выбор мероприятия"""
        text = "Выберите интересующее вас мероприятие:"

        keyboard = self.messenger.create_keyboard([
            [("Концерт", "event_concert")],
            [("Выставка", "event_exhibition")],
            [("Музей", "event_museum")]
        ])

        await self.messenger.send_message(user_id, text, keyboard)

    async def handle_event(self, user_id: str, callback_data: Optional[str]):
        """Обработка выбора мероприятия"""
        if not callback_data:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, выберите мероприятие с помощью кнопок."
            )
            return

        event_map = {
            "event_concert": EventType.CONCERT,
            "event_exhibition": EventType.EXHIBITION,
            "event_museum": EventType.MUSEUM
        }

        if callback_data in event_map:
            # Сохраняем выбор мероприятия
            state_manager.update_data(user_id, event=event_map[callback_data])

            # Переходим к пожеланиям
            state_manager.set_state(user_id, State.WISHES)
            await self.messenger.send_message(
                user_id,
                "Есть ли у вас какие-то пожелания или комментарии? (Напишите или отправьте '-' если нет)"
            )

    async def handle_wishes(self, user_id: str, text: str):
        """Обработка ввода пожеланий и завершение диалога"""
        if not text:
            await self.messenger.send_message(
                user_id,
                "Пожалуйста, введите ваши пожелания или '-' если их нет."
            )
            return

        # Сохраняем пожелания
        wishes = text.strip() if text.strip() != "-" else "Нет пожеланий"
        state_manager.update_data(user_id, wishes=wishes)

        # Получаем все данные пользователя
        user_data = state_manager.get_data(user_id)

        # Сохраняем в Яндекс.Таблицу
        success = await self.sheets.append_row(user_data.to_sheet_row())

        if success:
            await self.messenger.send_message(
                user_id,
                "Спасибо! Ваша заявка принята. С вами свяжется администратор."
            )
            logger.info(f"Заявка пользователя {user_id} успешно сохранена")
        else:
            await self.messenger.send_message(
                user_id,
                "Произошла ошибка при сохранении заявки. Пожалуйста, попробуйте позже или обратитесь к администратору."
            )
            logger.error(f"Не удалось сохранить заявку пользователя {user_id}")

        # Сбрасываем состояние пользователя
        state_manager.reset_user(user_id)
