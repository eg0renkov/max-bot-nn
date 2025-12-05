"""
Главный файл приложения
FastAPI сервер для приема вебхуков от мессенджера МАХ
"""
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from config import settings
from clients import MaxMessengerClient, YandexSheetsClient
from handlers import BotHandlers
from models import IncomingMessage

# Настройка логирования
logging.basicConfig(
    level=logging.INFO if settings.debug else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Глобальные клиенты
messenger_client: MaxMessengerClient = None
sheets_client: YandexSheetsClient = None
bot_handlers: BotHandlers = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager для инициализации и очистки ресурсов"""
    global messenger_client, sheets_client, bot_handlers

    # Инициализация при старте
    logger.info("Инициализация бота...")

    messenger_client = MaxMessengerClient(
        token=settings.max_bot_token,
        base_url=settings.max_api_base_url
    )

    sheets_client = YandexSheetsClient(
        api_token=settings.yandex_api_token,
        sheet_id=settings.yandex_sheet_id,
        api_url=settings.yandex_sheet_api_url
    )

    bot_handlers = BotHandlers(
        messenger_client=messenger_client,
        sheets_client=sheets_client
    )

    logger.info("Бот успешно инициализирован")

    yield

    # Очистка при завершении
    logger.info("Завершение работы бота...")


# Создание FastAPI приложения
app = FastAPI(
    title="МАХ Бот для регистрации на мероприятия",
    description="Бот для сбора заявок от ветеранов и родственников участников СВО",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Корневой эндпоинт для проверки работоспособности"""
    return {
        "status": "ok",
        "bot": "МАХ Messenger Bot",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    return {
        "status": "healthy",
        "messenger_configured": messenger_client is not None,
        "sheets_configured": sheets_client is not None
    }


@app.post("/webhook")
async def webhook(request: Request):
    """
    Эндпоинт для приема вебхуков от мессенджера МАХ

    Поддерживает два формата:

    1. Формат API МАХ (новый):
    {
        "event_type": "message" | "message_callback" | "message_edited",
        "timestamp": 1737500130100,
        "payload": {
            "user_id": "user_123",
            "message_id": "msg_456",
            "text": "Текст" (для message),
            "payload": "callback_data" (для message_callback),
            "callback_id": "cb_789" (для message_callback)
        }
    }

    2. Простой формат (для совместимости):
    {
        "message_id": "msg_123",
        "user_id": "user_456",
        "text": "Текст сообщения",
        "callback_data": "button_callback" (опционально)
    }
    """
    try:
        data = await request.json()
        logger.info(f"Получен вебхук: {data}")

        # Проверяем формат вебхука
        if "event_type" in data:
            # Новый формат API МАХ
            event_type = data.get("event_type")
            payload = data.get("payload", {})

            user_id = payload.get("user_id") or payload.get("user", {}).get("id")

            if not user_id:
                raise HTTPException(status_code=400, detail="Missing user_id in payload")

            if event_type == "message":
                # Входящее текстовое сообщение
                text = payload.get("text") or payload.get("body", {}).get("text")
                await bot_handlers.handle_message(
                    user_id=str(user_id),
                    text=text,
                    callback_data=None
                )

            elif event_type == "message_callback":
                # Нажатие на кнопку callback
                callback_data = payload.get("payload")
                callback_id = payload.get("callback_id")

                # Отправляем ответ на callback
                if callback_id:
                    await messenger_client.answer_callback(callback_id)

                await bot_handlers.handle_message(
                    user_id=str(user_id),
                    text=None,
                    callback_data=callback_data
                )

            elif event_type == "message_edited":
                # Редактирование сообщения (можно игнорировать)
                logger.info(f"Сообщение отредактировано пользователем {user_id}")

            else:
                logger.warning(f"Неизвестный тип события: {event_type}")

        else:
            # Старый простой формат (для совместимости)
            try:
                message = IncomingMessage(**data)
            except Exception as e:
                logger.error(f"Ошибка валидации сообщения: {e}")
                raise HTTPException(status_code=400, detail="Invalid message format")

            await bot_handlers.handle_message(
                user_id=message.user_id,
                text=message.text,
                callback_data=message.callback_data
            )

        return JSONResponse(
            content={"status": "ok", "message": "Event processed"},
            status_code=200
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка обработки вебхука: {e}", exc_info=True)
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )


@app.post("/webhook/callback")
async def webhook_callback(request: Request):
    """
    Эндпоинт для приема callback-запросов от кнопок

    Ожидаемая структура:
    {
        "callback_id": "cb_123",
        "user_id": "user_456",
        "callback_data": "button_callback",
        "message_id": "msg_789"
    }
    """
    try:
        data = await request.json()
        logger.info(f"Получен callback: {data}")

        user_id = data.get("user_id")
        callback_data = data.get("callback_data")
        callback_id = data.get("callback_id")

        if not user_id or not callback_data:
            raise HTTPException(status_code=400, detail="Missing required fields")

        # Отправляем ответ на callback (убирает индикатор загрузки)
        if callback_id:
            await messenger_client.answer_callback(callback_id)

        # Обработка callback как обычного сообщения
        await bot_handlers.handle_message(
            user_id=user_id,
            text=None,
            callback_data=callback_data
        )

        return JSONResponse(
            content={"status": "ok"},
            status_code=200
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка обработки callback: {e}", exc_info=True)
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )


@app.post("/test/send")
async def test_send_message(user_id: str, text: str):
    """
    Тестовый эндпоинт для отправки сообщений
    Использовать только для тестирования
    """
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Only available in debug mode")

    success = await messenger_client.send_message(user_id, text)
    return {"status": "sent" if success else "failed"}


def main():
    """Запуск сервера"""
    logger.info(f"Запуск сервера на {settings.host}:{settings.port}")
    logger.info(f"Debug режим: {settings.debug}")

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning"
    )


if __name__ == "__main__":
    main()
