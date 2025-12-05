"""
Скрипт для получения OAuth токена Яндекс
Использует Client ID и Client Secret для получения токена доступа
"""
import webbrowser
import urllib.parse

# Данные приложения Яндекс
CLIENT_ID = "7c8cc0599f344d1cb14b9c90360ae1ea"
CLIENT_SECRET = "4eeb09cf069843e4b5384c057f466d4c"
REDIRECT_URI = "https://oauth.yandex.ru/verification_code"

# Необходимые права (scope)
SCOPE = "cloud_api:disk.read cloud_api:disk.write"

print("=" * 70)
print("ПОЛУЧЕНИЕ OAUTH ТОКЕНА ЯНДЕКС")
print("=" * 70)

# Шаг 1: Формируем URL для авторизации
auth_url = (
    f"https://oauth.yandex.ru/authorize?"
    f"response_type=code&"
    f"client_id={CLIENT_ID}&"
    f"redirect_uri={urllib.parse.quote(REDIRECT_URI)}&"
    f"scope={urllib.parse.quote(SCOPE)}"
)

print("\nШаг 1: Получение кода авторизации")
print("-" * 70)
print("\n1. Сейчас откроется браузер с формой авторизации Яндекс")
print("2. Войдите в свой аккаунт Яндекс")
print("3. Разрешите доступ к Яндекс.Диску")
print("4. Скопируйте код подтверждения (verification code)")
print("\nНажмите Enter для продолжения...")
input()

# Открываем браузер
webbrowser.open(auth_url)

print("\nБраузер открыт. Дождитесь получения кода подтверждения.")
print("-" * 70)

# Шаг 2: Получаем код от пользователя
verification_code = input("\nВведите полученный код подтверждения: ").strip()

if not verification_code:
    print("\n[ERROR] Код не введен!")
    exit(1)

# Шаг 3: Обмениваем код на токен
print("\nШаг 2: Обмен кода на OAuth токен")
print("-" * 70)

import requests

token_url = "https://oauth.yandex.ru/token"

data = {
    "grant_type": "authorization_code",
    "code": verification_code,
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET
}

try:
    response = requests.post(token_url, data=data)
    response.raise_for_status()

    token_data = response.json()
    access_token = token_data.get("access_token")

    if access_token:
        print("\n[OK] OAuth токен успешно получен!")
        print("=" * 70)
        print("\nВаш OAuth токен:")
        print("-" * 70)
        print(access_token)
        print("-" * 70)

        # Сохраняем токен в .env файл
        print("\n\nСохранение токена в .env файл...")

        with open(".env", "r", encoding="utf-8") as f:
            env_content = f.read()

        # Обновляем токен
        if "YANDEX_API_TOKEN=" in env_content:
            lines = env_content.split("\n")
            new_lines = []
            for line in lines:
                if line.startswith("YANDEX_API_TOKEN="):
                    new_lines.append(f"YANDEX_API_TOKEN={access_token}")
                else:
                    new_lines.append(line)
            env_content = "\n".join(new_lines)
        else:
            env_content += f"\nYANDEX_API_TOKEN={access_token}\n"

        with open(".env", "w", encoding="utf-8") as f:
            f.write(env_content)

        print("[OK] Токен сохранен в .env файл!")

        print("\n" + "=" * 70)
        print("УСПЕШНО!")
        print("=" * 70)
        print("\nТеперь настройте ID таблицы:")
        print("1. Создайте таблицу на https://disk.yandex.ru/")
        print("2. Скопируйте ID из URL")
        print("3. Укажите в .env файле:")
        print("   YANDEX_SHEET_ID=ваш_id_таблицы")

    else:
        print("\n[ERROR] Не удалось получить токен")
        print(f"Ответ: {token_data}")

except requests.exceptions.RequestException as e:
    print(f"\n[ERROR] Ошибка при получении токена: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(f"Ответ сервера: {e.response.text}")
    exit(1)
