"""
Скрипт для тестирования вебхука
Отправляет тестовые запросы к локальному серверу
"""
import httpx
import asyncio
import json


async def test_webhook():
    """Тест отправки сообщения через вебхук"""
    url = "http://localhost:8000/webhook"

    # Тест 1: Команда /start
    print("\n=== Тест 1: Отправка /start ===")
    message = {
        "message_id": "msg_001",
        "user_id": "test_user_123",
        "text": "/start",
        "timestamp": "2025-12-05T10:00:00Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    # Тест 2: Выбор категории (callback)
    print("\n=== Тест 2: Выбор 'Ветеран' ===")
    await asyncio.sleep(1)

    callback_message = {
        "message_id": "msg_002",
        "user_id": "test_user_123",
        "callback_data": "category_veteran",
        "timestamp": "2025-12-05T10:00:10Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=callback_message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    # Тест 3: Ввод ФИО
    print("\n=== Тест 3: Ввод ФИО ===")
    await asyncio.sleep(1)

    fio_message = {
        "message_id": "msg_003",
        "user_id": "test_user_123",
        "text": "Иванов Иван Иванович",
        "timestamp": "2025-12-05T10:00:20Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=fio_message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    # Тест 4: Ввод даты рождения
    print("\n=== Тест 4: Ввод даты рождения ===")
    await asyncio.sleep(1)

    dob_message = {
        "message_id": "msg_004",
        "user_id": "test_user_123",
        "text": "01.01.1990",
        "timestamp": "2025-12-05T10:00:30Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=dob_message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    # Тест 5: Ввод телефона
    print("\n=== Тест 5: Ввод телефона ===")
    await asyncio.sleep(1)

    phone_message = {
        "message_id": "msg_005",
        "user_id": "test_user_123",
        "text": "+7 900 123-45-67",
        "timestamp": "2025-12-05T10:00:40Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=phone_message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    # Тест 6: Выбор мероприятия
    print("\n=== Тест 6: Выбор 'Концерт' ===")
    await asyncio.sleep(1)

    event_message = {
        "message_id": "msg_006",
        "user_id": "test_user_123",
        "callback_data": "event_concert",
        "timestamp": "2025-12-05T10:00:50Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=event_message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    # Тест 7: Ввод пожеланий
    print("\n=== Тест 7: Ввод пожеланий ===")
    await asyncio.sleep(1)

    wishes_message = {
        "message_id": "msg_007",
        "user_id": "test_user_123",
        "text": "Хотел бы посетить вечернее мероприятие",
        "timestamp": "2025-12-05T10:01:00Z"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=wishes_message)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    print("\n=== Все тесты выполнены ===")


async def test_health():
    """Проверка здоровья сервера"""
    url = "http://localhost:8000/health"

    print("\n=== Проверка здоровья сервера ===")

    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")


async def test_relative_parent():
    """Тест сценария с родителем (должен получить отказ)"""
    url = "http://localhost:8000/webhook"

    print("\n=== Тест сценария 'Родитель' (отказ) ===")

    # Шаг 1: /start
    message1 = {
        "message_id": "msg_101",
        "user_id": "test_user_parent",
        "text": "/start",
    }

    async with httpx.AsyncClient() as client:
        await client.post(url, json=message1)

    await asyncio.sleep(0.5)

    # Шаг 2: Выбор "Родственник"
    message2 = {
        "message_id": "msg_102",
        "user_id": "test_user_parent",
        "callback_data": "category_relative",
    }

    async with httpx.AsyncClient() as client:
        await client.post(url, json=message2)

    await asyncio.sleep(0.5)

    # Шаг 3: Выбор "Родитель"
    message3 = {
        "message_id": "msg_103",
        "user_id": "test_user_parent",
        "callback_data": "relative_parent",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=message3)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

    print("Пользователь должен получить сообщение об отказе")


if __name__ == "__main__":
    print("=== Тестирование вебхука МАХ бота ===")
    print("Убедитесь, что сервер запущен на http://localhost:8000")

    asyncio.run(test_health())
    asyncio.run(test_webhook())
    asyncio.run(test_relative_parent())
