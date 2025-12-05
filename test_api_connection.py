"""
Скрипт для проверки подключения к API МАХ
Проверяет токен и основные методы API
"""
import asyncio
import sys
from dotenv import load_dotenv
from config import settings
from clients import MaxMessengerClient

# Загружаем переменные окружения
load_dotenv()


async def test_api_connection():
    """Тест подключения к API МАХ"""
    print("=" * 60)
    print("ПРОВЕРКА ПОДКЛЮЧЕНИЯ К API МАХ")
    print("=" * 60)

    # Проверка токена
    print(f"\n1. Токен: {settings.max_bot_token[:20]}...{settings.max_bot_token[-10:]}")
    print(f"2. API URL: {settings.max_api_base_url}")

    # Создаем клиент
    client = MaxMessengerClient(
        token=settings.max_bot_token,
        base_url=settings.max_api_base_url
    )

    # Тест 1: Получение информации о боте
    print("\n" + "-" * 60)
    print("ТЕСТ 1: Получение информации о боте (GET /me)")
    print("-" * 60)

    bot_info = await client.get_me()

    if bot_info:
        print("[OK] Успешно подключено к API MAX!")
        print(f"\nИнформация о боте:")
        print(f"  - ID: {bot_info.get('user_id')}")
        print(f"  - Имя: {bot_info.get('name')}")
        print(f"  - Username: {bot_info.get('username')}")
        print(f"  - Это бот: {bot_info.get('is_bot')}")
        print(f"  - Последняя активность: {bot_info.get('last_activity_time')}")
    else:
        print("[ERROR] Не удалось подключиться к API MAX")
        print("Проверьте:")
        print("  - Правильность токена")
        print("  - Доступность API: https://platform-api.max.ru")
        print("  - Подключение к интернету")
        return False

    # Тест 2: Создание клавиатуры
    print("\n" + "-" * 60)
    print("ТЕСТ 2: Создание inline клавиатуры")
    print("-" * 60)

    try:
        keyboard = client.create_keyboard([
            [("Ветеран/участник СВО", "category_veteran")],
            [("Родственник участника СВО", "category_relative")]
        ])
        print("[OK] Клавиатура создана успешно")
        print(f"  - Количество рядов: {len(keyboard.buttons)}")
        print(f"  - Кнопок в первом ряду: {len(keyboard.buttons[0])}")
    except Exception as e:
        print(f"[ERROR] Ошибка создания клавиатуры: {e}")
        return False

    # Тест 3: Проверка формата MAX клавиатуры
    print("\n" + "-" * 60)
    print("ТЕСТ 3: Создание MAX inline клавиатуры")
    print("-" * 60)

    try:
        max_keyboard = client.create_max_keyboard([
            [("Кнопка 1", "btn_1"), ("Кнопка 2", "btn_2")],
            [("Кнопка 3", "btn_3")]
        ])
        print("[OK] MAX клавиатура создана успешно")
        print(f"  - Тип первой кнопки: {max_keyboard.buttons[0][0].type}")
        print(f"  - Текст первой кнопки: {max_keyboard.buttons[0][0].text}")
        print(f"  - Payload: {max_keyboard.buttons[0][0].payload}")
    except Exception as e:
        print(f"[ERROR] Ошибка создания MAX клавиатуры: {e}")
        return False

    print("\n" + "=" * 60)
    print("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
    print("=" * 60)
    print("\nБот готов к работе!")
    print("\nДля запуска бота выполните:")
    print("  python main.py")
    print("\nИли для тестирования вебхуков:")
    print("  python test_webhook.py")

    return True


async def test_send_message_to_user():
    """
    Тест отправки сообщения пользователю
    ВНИМАНИЕ: Требует указания user_id
    """
    print("\n" + "=" * 60)
    print("ДОПОЛНИТЕЛЬНЫЙ ТЕСТ: Отправка сообщения")
    print("=" * 60)

    user_id = input("\nВведите user_id для отправки тестового сообщения (или Enter для пропуска): ").strip()

    if not user_id:
        print("Пропущено")
        return

    client = MaxMessengerClient(
        token=settings.max_bot_token,
        base_url=settings.max_api_base_url
    )

    print(f"\nОтправка сообщения пользователю {user_id}...")

    keyboard = client.create_keyboard([
        [("Тест 1", "test_1"), ("Тест 2", "test_2")]
    ])

    result = await client.send_message(
        user_id=user_id,
        text="Тестовое сообщение от бота MAX!",
        keyboard=keyboard
    )

    if result:
        print("[OK] Сообщение отправлено успешно!")
        print(f"Результат: {result}")
    else:
        print("[ERROR] Не удалось отправить сообщение")
        print("Проверьте правильность user_id")


if __name__ == "__main__":
    print("\nТестирование API MAX Messenger Bot\n")

    try:
        # Основные тесты
        success = asyncio.run(test_api_connection())

        if success and len(sys.argv) > 1 and sys.argv[1] == "--interactive":
            # Дополнительный тест отправки сообщения (только в интерактивном режиме)
            asyncio.run(test_send_message_to_user())
        else:
            if not success:
                sys.exit(1)

    except KeyboardInterrupt:
        print("\n\nТестирование прервано пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
