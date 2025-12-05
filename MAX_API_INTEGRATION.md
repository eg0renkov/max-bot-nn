# Интеграция с API МАХ

## Базовая информация

**Базовый URL:** `https://platform-api.max.ru`
**Документация:** https://dev.max.ru/docs-api
**Старый домен:** `botapi.max.ru` (не использовать, устарел с 1 октября)

## Авторизация

Токен передается в заголовке `Authorization` без префикса:

```http
Authorization: <ваш_токен>
```

**Важно:** Передача токена через query-параметры больше не поддерживается.

## Основные методы API

### 1. Получить информацию о боте

```http
GET https://platform-api.max.ru/me
```

**Ответ:**
```json
{
  "user_id": 1,
  "name": "My Bot",
  "username": "my_bot",
  "is_bot": true,
  "last_activity_time": 1737500130100
}
```

### 2. Отправить сообщение

```http
POST https://platform-api.max.ru/messages
Content-Type: application/json
```

**Тело запроса:**
```json
{
  "user_id": "user_123",
  "text": "Привет!",
  "attachments": [
    {
      "type": "inline_keyboard",
      "payload": {
        "buttons": [
          [
            {
              "type": "callback",
              "text": "Кнопка 1",
              "payload": "button_1_data"
            },
            {
              "type": "callback",
              "text": "Кнопка 2",
              "payload": "button_2_data"
            }
          ],
          [
            {
              "type": "link",
              "text": "Открыть ссылку",
              "payload": "https://example.com"
            }
          ]
        ]
      }
    }
  ]
}
```

**Альтернатива:** Вместо `user_id` можно использовать `chat_id`.

### 3. Ответить на callback

```http
POST https://platform-api.max.ru/answers
Content-Type: application/json
```

**Тело запроса:**
```json
{
  "callback_id": "cb_12345",
  "text": "Обработано",
  "show_alert": false
}
```

### 4. Получить обновления (Long Polling)

```http
GET https://platform-api.max.ru/updates?limit=100&offset=0
```

**Параметры:**
- `limit` - максимальное количество обновлений (по умолчанию 100)
- `offset` - смещение для получения следующих обновлений

## Типы кнопок

Inline клавиатура поддерживает следующие типы кнопок:

1. **callback** - отправляет событие `message_callback`
   ```json
   {
     "type": "callback",
     "text": "Текст кнопки",
     "payload": "данные_для_обработки"
   }
   ```

2. **link** - открывает URL
   ```json
   {
     "type": "link",
     "text": "Открыть сайт",
     "payload": "https://example.com"
   }
   ```

3. **request_contact** - запрашивает контакт пользователя
   ```json
   {
     "type": "request_contact",
     "text": "Поделиться контактом"
   }
   ```

4. **request_geo_location** - запрашивает геолокацию
   ```json
   {
     "type": "request_geo_location",
     "text": "Отправить местоположение"
   }
   ```

5. **open_app** - открывает мини-приложение
   ```json
   {
     "type": "open_app",
     "text": "Открыть приложение",
     "payload": "app_url"
   }
   ```

6. **message** - отправляет текстовое сообщение
   ```json
   {
     "type": "message",
     "text": "Кнопка",
     "payload": "текст_сообщения"
   }
   ```

## Ограничения

- **Максимум кнопок:** 210 кнопок в клавиатуре
- **Максимум рядов:** 30 рядов
- **Кнопок в ряду:**
  - Обычно: до 7 кнопок
  - Для типов `link`, `open_app`, `request_geo_location`, `request_contact`: до 3 кнопок

## Вебхуки

**Протокол:** Только HTTPS (включая самоподписанные сертификаты)

**События:**
- `message` - входящее текстовое сообщение
- `message_callback` - нажатие на кнопку типа `callback`
- `message_edited` - редактирование сообщения

**Формат события (предположительный):**
```json
{
  "event_type": "message_callback",
  "timestamp": 1737500130100,
  "payload": {
    "callback_id": "cb_12345",
    "user_id": "user_123",
    "message_id": "msg_456",
    "payload": "button_data"
  }
}
```

## Коды ответов HTTP

- **200** - Успех
- **400** - Ошибка запроса (неверные параметры)
- **401** - Ошибка аутентификации (неверный токен)
- **404** - Ресурс не найден
- **429** - Превышен лимит запросов (rate limit)
- **503** - Сервис недоступен

## Настройка бота в нашем приложении

### 1. Получение токена

1. Зарегистрируйте бота в мессенджере МАХ
2. Получите токен доступа
3. Укажите токен в `.env` файле:
   ```env
   MAX_BOT_TOKEN=your_actual_token_here
   ```

### 2. Выбор режима получения обновлений

#### Вариант A: Webhook (рекомендуется для продакшна)

1. Разместите бот на сервере с HTTPS
2. Настройте вебхук в панели управления ботом МАХ
3. Укажите URL: `https://your-domain.com/webhook`
4. Бот будет получать события автоматически

#### Вариант B: Long Polling (для разработки/тестирования)

1. Запустите бот локально
2. Используйте метод `get_updates()` для получения событий
3. Пример кода в `main.py` (опционально добавить)

### 3. Тестирование

```bash
# Проверка работоспособности API
curl -H "Authorization: your_token" https://platform-api.max.ru/me

# Отправка тестового сообщения
curl -X POST https://platform-api.max.ru/messages \
  -H "Authorization: your_token" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "text": "Тестовое сообщение"
  }'
```

## Примеры использования в коде

### Отправка простого сообщения

```python
from clients import MaxMessengerClient

client = MaxMessengerClient(token="your_token")
await client.send_message(
    user_id="user_123",
    text="Привет!"
)
```

### Отправка сообщения с кнопками

```python
keyboard = client.create_keyboard([
    [("Кнопка 1", "btn_1"), ("Кнопка 2", "btn_2")],
    [("Кнопка 3", "btn_3")]
])

await client.send_message(
    user_id="user_123",
    text="Выберите действие:",
    keyboard=keyboard
)
```

### Обработка callback

```python
# В вебхук приходит событие с callback_id
await client.answer_callback(
    callback_id="cb_12345",
    text="Обработано"
)
```

## Troubleshooting

### Ошибка 401 (Unauthorized)

- Проверьте правильность токена в `.env`
- Убедитесь что токен передается БЕЗ префикса "Bearer"
- Проверьте что токен не содержит лишних пробелов

### Ошибка 400 (Bad Request)

- Проверьте структуру JSON
- Убедитесь что все обязательные поля заполнены
- Проверьте правильность типов данных

### Сообщения не приходят

- Проверьте что вебхук настроен правильно
- Убедитесь что сервер доступен по HTTPS
- Проверьте логи на ошибки

### Кнопки не работают

- Проверьте что тип кнопки установлен как "callback"
- Убедитесь что payload заполнен
- Проверьте обработчик callback в коде
