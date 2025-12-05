"""
Скрипт для проверки токена Яндекс.Диска
и помощи в настройке таблицы
"""
import asyncio
import httpx
from config import settings

async def test_yandex_token():
    """Проверка токена Яндекс.Диска"""
    print("=" * 70)
    print("ПРОВЕРКА ТОКЕНА ЯНДЕКС.ДИСКА")
    print("=" * 70)

    token = settings.yandex_api_token
    print(f"\n1. Токен: {token[:20]}...{token[-10:]}")

    # Проверка токена через API
    url = "https://cloud-api.yandex.net/v1/disk"
    headers = {
        "Authorization": f"OAuth {token}"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, timeout=10.0)
            response.raise_for_status()

            data = response.json()
            print("\n[OK] Токен работает!")
            print("\nИнформация о диске:")
            print(f"  - Всего места: {data.get('total_space', 0) / (1024**3):.2f} GB")
            print(f"  - Использовано: {data.get('used_space', 0) / (1024**3):.2f} GB")
            print(f"  - Свободно: {(data.get('total_space', 0) - data.get('used_space', 0)) / (1024**3):.2f} GB")

            return True

    except httpx.HTTPError as e:
        print(f"\n[ERROR] Ошибка при проверке токена: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Ответ сервера: {e.response.text}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Неожиданная ошибка: {e}")
        return False


async def list_files():
    """Список файлов на Яндекс.Диске"""
    print("\n" + "=" * 70)
    print("СПИСОК ФАЙЛОВ НА ЯНДЕКС.ДИСКЕ")
    print("=" * 70)

    token = settings.yandex_api_token
    url = "https://cloud-api.yandex.net/v1/disk/resources"
    headers = {
        "Authorization": f"OAuth {token}"
    }

    params = {
        "path": "/",
        "limit": 100,
        "fields": "name,type,path,created,modified,mime_type"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params, timeout=10.0)
            response.raise_for_status()

            data = response.json()
            items = data.get("_embedded", {}).get("items", [])

            if not items:
                print("\n[INFO] На диске пока нет файлов")
            else:
                print(f"\nНайдено файлов: {len(items)}")
                print("\nФайлы и папки:")
                print("-" * 70)

                # Ищем таблицы
                tables = []
                for item in items:
                    name = item.get("name", "")
                    item_type = item.get("type", "")
                    mime_type = item.get("mime_type", "")
                    path = item.get("path", "")

                    # Определяем иконку
                    if item_type == "dir":
                        icon = "[DIR]"
                    elif name.endswith((".xlsx", ".xls")):
                        icon = "[XLS]"
                        tables.append((name, path))
                    elif name.endswith(".csv"):
                        icon = "[CSV]"
                        tables.append((name, path))
                    else:
                        icon = "[FILE]"

                    print(f"{icon} {name}")

                # Если найдены таблицы
                if tables:
                    print("\n" + "=" * 70)
                    print("НАЙДЕНЫ ТАБЛИЦЫ:")
                    print("=" * 70)
                    for i, (name, path) in enumerate(tables, 1):
                        print(f"{i}. {name}")
                        print(f"   Путь: {path}")

            return True

    except httpx.HTTPError as e:
        print(f"\n[ERROR] Ошибка при получении списка файлов: {e}")
        return False


async def create_sample_table():
    """Создание примера таблицы"""
    print("\n" + "=" * 70)
    print("СОЗДАНИЕ ТАБЛИЦЫ")
    print("=" * 70)

    print("\nДля работы бота нужна таблица с заголовками:")
    print("Дата и время | Категория | ФИО | Дата рождения | Телефон | Мероприятие | Пожелания")

    print("\n" + "-" * 70)
    print("ИНСТРУКЦИЯ:")
    print("-" * 70)
    print("\n1. Перейдите на https://disk.yandex.ru/")
    print("\n2. Нажмите кнопку 'Создать' -> 'Таблицу'")
    print("\n3. Назовите таблицу, например: 'Заявки МАХ Бот'")
    print("\n4. В первой строке создайте заголовки:")
    print("   A1: Дата и время")
    print("   B1: Категория")
    print("   C1: ФИО")
    print("   D1: Дата рождения")
    print("   E1: Телефон")
    print("   F1: Мероприятие")
    print("   G1: Пожелания")
    print("\n5. Скопируйте название файла (например: 'Заявки МАХ Бот.xlsx')")
    print("\n6. Укажите название в .env файле:")
    print("   YANDEX_SHEET_ID=/Заявки МАХ Бот.xlsx")
    print("\n   (Обязательно с / в начале!)")


async def test_table_access():
    """Проверка доступа к таблице"""
    print("\n" + "=" * 70)
    print("ПРОВЕРКА ДОСТУПА К ТАБЛИЦЕ")
    print("=" * 70)

    sheet_id = settings.yandex_sheet_id

    if sheet_id == "your_sheet_id_here":
        print("\n[WARNING] ID таблицы не настроен в .env файле")
        print("Настройте YANDEX_SHEET_ID в файле .env")
        return False

    print(f"\nID таблицы: {sheet_id}")

    token = settings.yandex_api_token
    url = "https://cloud-api.yandex.net/v1/disk/resources"
    headers = {
        "Authorization": f"OAuth {token}"
    }

    params = {
        "path": sheet_id
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params, timeout=10.0)
            response.raise_for_status()

            data = response.json()
            print("\n[OK] Таблица найдена!")
            print(f"\nИнформация:")
            print(f"  - Название: {data.get('name')}")
            print(f"  - Тип: {data.get('type')}")
            print(f"  - Размер: {data.get('size', 0) / 1024:.2f} KB")
            print(f"  - Создана: {data.get('created')}")

            return True

    except httpx.HTTPError as e:
        print(f"\n[ERROR] Таблица не найдена: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Ответ сервера: {e.response.text}")
        print("\nПроверьте:")
        print("  - Правильность пути к файлу")
        print("  - Файл должен существовать на Яндекс.Диске")
        print("  - Путь должен начинаться с /")
        return False


async def main():
    """Главная функция"""
    print("\nПроверка интеграции с Яндекс.Диском\n")

    # Тест 1: Проверка токена
    token_ok = await test_yandex_token()
    if not token_ok:
        print("\n[ERROR] Токен не работает. Проверьте YANDEX_API_TOKEN в .env")
        return

    # Тест 2: Список файлов
    await list_files()

    # Тест 3: Инструкция по созданию таблицы
    await create_sample_table()

    # Тест 4: Проверка доступа к таблице (если настроена)
    await test_table_access()

    print("\n" + "=" * 70)
    print("ГОТОВО!")
    print("=" * 70)
    print("\nСледующие шаги:")
    print("1. Создайте таблицу на Яндекс.Диске (если ещё не создали)")
    print("2. Укажите путь к таблице в .env: YANDEX_SHEET_ID=/название_файла.xlsx")
    print("3. Запустите бота: python main.py")


if __name__ == "__main__":
    asyncio.run(main())
