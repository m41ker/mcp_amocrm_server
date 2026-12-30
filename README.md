# 🤖 MCP-сервер для amoCRM

AI-интеграция с amoCRM через протокол **MCP (Model Context Protocol)**. Позволяет AI-агентам (Claude, Cursor, ChatGPT) работать с вашей CRM: читать контакты, сделки, задачи и создавать новые сущности.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![MCP](https://img.shields.io/badge/MCP-1.30-purple)
![Pydantic](https://img.shields.io/badge/Pydantic-2.14-green)
![amoCRM](https://img.shields.io/badge/amоCRM-API_v4-orange)
![OAuth](https://img.shields.io/badge/OAuth-2.0-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Проблема и решение

AI-агенты не имеют прямого доступа к CRM-данным. Чтобы Claude или другой AI мог работать с amoCRM, нужен **стандартизированный интерфейс**.

**MCP-сервер решает эту задачу:** предоставляет AI-агентам доступ к amoCRM через открытый протокол Model Context Protocol. AI может читать данные (Resources), выполнять действия (Tools) и использовать готовые шаблоны запросов (Prompts).

## ✨ Возможности

### Resources (чтение данных)
- ✅ `amo://contacts` — список контактов
- ✅ `amo://leads/active` — активные сделки
- ✅ `amo://tasks/overdue` — просроченные задачи
- ✅ `amo://companies` — список компаний

### Tools (изменение данных)
- ✅ `create_contact` — создать контакт (имя, телефон, email)
- ✅ `update_lead_status` — обновить статус сделки
- ✅ `add_note` — добавить заметку к любой сущности
- ✅ `create_task` — создать задачу с дедлайном

### Prompts (шаблоны для AI)
- ✅ `lead_summary` — сводка по сделке
- ✅ `client_history` — история взаимодействий с клиентом

### Технические особенности
- ✅ OAuth 2.0 авторизация (безопасно, стандарт индустрии)
- ✅ Автоматическое обновление токенов (refresh_token)
- ✅ Retry-логика при 401 ошибках
- ✅ Pydantic-валидация моделей данных
- ✅ MCP SDK 1.x (FastMCP)
- ✅ Собственный MCP-клиент для тестирования (`mcp_client.py`)

## 🏗 Архитектура

```
mcp_amocrm_server/
├── get_token.py        # Скрипт OAuth-авторизации (получение токенов)
├── config.py           # Конфигурация из .env
├── amo_client.py       # Клиент для amoCRM API v4
├── models.py           # Pydantic-модели (Contact, Lead, Task, Note, Company)
├── server.py           # MCP-сервер (Resources, Tools, Prompts)
├── mcp_client.py       # MCP-клиент для тестирования
├── test_client.py      # Тесты интеграции
├── requirements.txt    # Python-зависимости
├── .env.example        # Пример конфигурации
├── .env                # Реальные ключи (НЕ в git!)
└── .gitignore
```

### Пайплайн работы

```
AI-агент (Claude/Cursor) или MCP-клиент
   │
   ▼
MCP-сервер (server.py) через stdio-транспорт
   │
   ├─ Resources → GET-запросы к amoCRM API
   ├─ Tools     → POST/PATCH-запросы к amoCRM API
   └─ Prompts   → Шаблоны для генерации отчётов
   │
   ▼
amoCRM API v4 (https://DOMAIN.amocrm.ru/api/v4)
   │
   ▼
Ваши данные: контакты, сделки, задачи, компании
```

### OAuth 2.0 Flow

```
1. python get_token.py
   │
   ▼
2. Открывается браузер → авторизация в amoCRM
   │
   ▼
3. amoCRM возвращает code в redirect_uri
   │
   ▼
4. Скрипт обменивает code на access_token + refresh_token
   │
   ▼
5. Токены сохраняются в .env
   │
   ▼
6. server.py использует access_token для API-запросов
   │
   ▼
7. При истечении access_token → автоматическое обновление через refresh_token
```

## 🚀 Быстрый старт

### 1. Клонирование

```bash
git clone https://github.com/m41ker/mcp_amocrm_server.git
cd mcp_amocrm_server
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 3. Создание интеграции в amoCRM

1. Зайди в amoCRM → **Настройки** → **Интеграции** → **Внешняя интеграция** → **Создать**
2. Заполни:
   - **Название:** `MCP Server`
   - **Redirect URI:** `http://localhost:8080/auth/callback`
   - **Доступ:** отметь "Предоставить доступ: Все"
3. Сохрани → откроется вкладка **"Ключи"**
4. Скопируй **Client ID** и **Client Secret**

### 4. Настройка .env

Скопируй `.env.example` в `.env`:

```bash
cp .env.example .env
```

Заполни `.env`:

```env
AMO_DOMAIN=твой_домен  # Например: mignatov (без .amocrm.ru)
AMO_CLIENT_ID=из_раздела_Ключи
AMO_CLIENT_SECRET=из_раздела_Ключи
AMO_REDIRECT_URI=http://localhost:8080/auth/callback
AMO_ACCESS_TOKEN=  # Заполнится автоматически
AMO_REFRESH_TOKEN=  # Заполнится автоматически
```

### 5. Получение токенов

```bash
python get_token.py
```

Скрипт откроет браузер → войди в amoCRM → нажми "Разрешить" → скопируй код из адресной строки → вставь в терминал.

### 6. Тестирование

```bash
python test_client.py      # Тесты интеграции
python mcp_client.py       # MCP-клиент (проверка протокола)
```

### 7. Запуск MCP-сервера

```bash
python server.py
```

Сервер запустится в режиме stdio и будет готов к подключению AI-агентов.

## 🔌 Подключение к AI-агентам

### Cursor

Создай `.cursor/mcp.json` в корне проекта:

```json
{
  "mcpServers": {
    "amocrm": {
      "command": "python",
      "args": ["server.py"]
    }
  }
}
```

### Claude Desktop

Добавь в `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "amocrm": {
      "command": "python",
      "args": ["C:\\Users\\Ma1ker\\Desktop\\AIEngineer\\ai-portfolio\\mcp_amocrm_server\\server.py"],
      "env": {
        "AMO_DOMAIN": "mignatov",
        "AMO_CLIENT_ID": "твой_client_id",
        "AMO_CLIENT_SECRET": "твой_client_secret",
        "AMO_ACCESS_TOKEN": "твой_access_token",
        "AMO_REFRESH_TOKEN": "твой_refresh_token",
        "AMO_REDIRECT_URI": "http://localhost:8080/auth/callback"
      }
    }
  }
}
```

### VS Code + Roo Code

Roo Code → Settings → MCP Servers → Edit Global MCP:

```json
{
  "mcpServers": {
    "amocrm": {
      "command": "python",
      "args": ["C:\\Users\\Ma1ker\\Desktop\\AIEngineer\\ai-portfolio\\mcp_amocrm_server\\server.py"]
    }
  }
}
```

## 📊 Примеры использования

### Пример 1: AI читает контакты

**Запрос к AI:** "Покажи последние 5 контактов в amoCRM"

**AI вызывает:** `amo://contacts` (Resource)

**Результат:**
```
- ID: 12345, Имя: Иванов Иван
- ID: 12346, Имя: Петров Пётр
- ID: 12347, Имя: Сидорова Анна
```

### Пример 2: AI создаёт контакт

**Запрос к AI:** "Добавь контакт: Мария Смирнова, телефон +79991234567, email maria@example.com"

**AI вызывает:** `create_contact(name="Мария Смирнова", phone="+79991234567", email="maria@example.com")`

**Результат:** `✅ Контакт создан! ID: 12348, Имя: Мария Смирнова`

### Пример 3: AI создаёт сводку по сделке

**Запрос к AI:** "Сделай сводку по сделке #5678"

**AI вызывает:** `lead_summary(lead_id=5678)` (Prompt)

**Результат:**
```
# Сводка по сделке #5678

**Название:** Поставка оборудования
**Сумма:** 500000 ₽
**Статус ID:** 142 (В работе)
**Создана:** 2026-12-15 10:30
**Обновлена:** 2026-12-29 14:20
```

### Пример 4: AI добавляет заметку

**Запрос к AI:** "Добавь заметку к сделке #5678: 'Клиент просил перезвонить в понедельник'"

**AI вызывает:** `add_note(entity_type="leads", entity_id=5678, note_text="Клиент просил перезвонить в понедельник")`

**Результат:** `✅ Заметка добавлена! ID: 9876`

## 🧪 Тестирование

```bash
python test_client.py      # Тесты интеграции с amoCRM API
python mcp_client.py       # MCP-клиент (проверка протокола)
```

Тесты проверяют:
- ✅ Подключение к amoCRM API
- ✅ Получение информации об аккаунте
- ✅ Чтение контактов, сделок, задач, компаний
- ✅ Автоматическое обновление токенов
- ✅ MCP stdio-транспорт (JSON-RPC)

## 🔧 Технологии

| Компонент | Технология |
|---|---|
| Язык | Python 3.12 |
| MCP SDK | 1.30.0 (FastMCP) |
| CRM API | amoCRM REST API v4 |
| Авторизация | OAuth 2.0 |
| Валидация | Pydantic 2.14 |
| HTTP-клиент | requests |
| Конфигурация | python-dotenv |

## 🛡 Безопасность

- API-ключи только в `.env` (никогда в коде)
- `.env` в `.gitignore` и `.dockerignore`
- OAuth 2.0 — стандарт индустрии (безопаснее API-ключей)
- Access_token автоматически обновляется через refresh_token
- Токены хранятся локально, не передаются третьим лицам

## 📈 Roadmap

- [ ] Docker-контейнер для production-деплоя
- [ ] Веб-интерфейс для управления интеграцией
- [ ] Поддержка webhook-уведомлений от amoCRM
- [ ] Кэширование данных для снижения нагрузки на API
- [ ] Поддержка нескольких аккаунтов amoCRM
- [ ] Интеграция с другими CRM (Bitrix24, Salesforce)
- [ ] A/B-тестирование промптов
- [ ] Метрики использования через LangSmith

## 👤 Автор

**Игнатов Михаил**
- GitHub: https://github.com/m41ker
- Email: ai-mikhail.pro@yandex.ru
- Telegram @i_mikhail1

## 📄 Лицензия

MIT License