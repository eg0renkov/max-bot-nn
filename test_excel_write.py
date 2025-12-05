"""
Тестирование записи в Яндекс.Таблицу
"""
import asyncio
from datetime import datetime
from clients import YandexSheetsClient
from config import settings


async def test_write_to_sheet():
    """Тест записи данных в таблицу"""
    print("=" * 70)
    print("ТЕСТ ЗАПИСИ В ЯНДЕКС.ТАБЛИЦУ")
    print("=" * 70)

    # Создаем клиент
    client = YandexSheetsClient(
        api_token=settings.yandex_api_token,
        sheet_id=settings.yandex_sheet_id,
        api_url=settings.yandex_sheet_api_url
    )

    print(f"\nТаблица: {settings.yandex_sheet_id}")

    # Тестовые данные
    test_row = [
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  # Дата и время
        "Ветеран/участник СВО",  # Категория
        "Иванов Иван Иванович",  # ФИО
        "01.01.1990",  # Дата рождения
        "+7 900 123-45-67",  # Телефон
        "Концерт",  # Мероприятие
        "Хотел бы посетить вечернее мероприятие"  # Пожелания
    ]

    print("\nТестовые данные:")
    print("-" * 70)
    for i, value in enumerate(test_row, 1):
        print(f"{i}. {value}")

    print("\n" + "-" * 70)
    print("Добавление строки в таблицу...")
    print("-" * 70)

    success = await client.append_row(test_row)

    if success:
        print("\n[OK] Строка успешно добавлена в таблицу!")
        print("\nПроверьте таблицу на Яндекс.Диске:")
        print(f"https://disk.yandex.ru/")
        print("\nОткройте файл 'таблица макс.xlsx' и убедитесь что данные добавлены")
    else:
        print("\n[ERROR] Не удалось добавить строку в таблицу")
        print("Проверьте логи выше для деталей")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(test_write_to_sheet())
