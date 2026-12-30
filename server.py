"""MCP-сервер для интеграции с amoCRM.

Предоставляет AI-агентам доступ к данным amoCRM через стандартный протокол MCP.

Resources:
  - amo://contacts          — список контактов
  - amo://leads/active      — активные сделки
  - amo://tasks/overdue     — просроченные задачи
  - amo://companies         — список компаний

Tools:
  - create_contact          — создать контакт
  - update_lead_status      — обновить статус сделки
  - add_note                — добавить заметку
  - create_task             — создать задачу

Prompts:
  - lead_summary            — сводка по сделке
  - client_history          — история клиента
"""

import sys
import json
import time
from mcp.server.fastmcp import FastMCP
from amo_client import AmoCRMClient
from config import check_config

# ВАЖНО: все диагностические сообщения — в stderr, чтобы не ломать JSON-RPC в stdout
def log(msg: str):
    print(msg, file=sys.stderr, flush=True)

# Проверяем конфигурацию при запуске
if not check_config():
    sys.exit(1)

# Создаём MCP-сервер
mcp = FastMCP("amoCRM MCP Server")

# Глобальный клиент
client = AmoCRMClient()


# ============================================================
# RESOURCES (ресурсы для чтения данных)
# ============================================================

@mcp.resource("amo://contacts")
def get_contacts_resource() -> str:
    """Список контактов amoCRM."""
    data = client.get_contacts(limit=20)
    contacts = data.get("_embedded", {}).get("items", [])
    
    if not contacts:
        return "Контакты не найдены."
    
    result = []
    for c in contacts:
        result.append(f"- ID: {c['id']}, Имя: {c['name']}")
    
    return "\n".join(result)


@mcp.resource("amo://leads/active")
def get_active_leads_resource() -> str:
    """Активные сделки amoCRM."""
    data = client.get_leads(limit=20)
    leads = data.get("_embedded", {}).get("items", [])
    
    if not leads:
        return "Активные сделки не найдены."
    
    result = []
    for lead in leads:
        price = lead.get("price", 0)
        result.append(f"- ID: {lead['id']}, Название: {lead['name']}, Сумма: {price} ₽")
    
    return "\n".join(result)


@mcp.resource("amo://tasks/overdue")
def get_overdue_tasks_resource() -> str:
    """Просроченные задачи amoCRM."""
    data = client.get_tasks(limit=20)
    tasks = data.get("_embedded", {}).get("items", [])
    
    if not tasks:
        return "Просроченные задачи не найдены."
    
    now = int(time.time())
    overdue = [t for t in tasks if t.get("complete_till", 0) < now]
    
    if not overdue:
        return "Нет просроченных задач."
    
    result = []
    for task in overdue:
        result.append(f"- ID: {task['id']}, Текст: {task['text']}")
    
    return "\n".join(result)


@mcp.resource("amo://companies")
def get_companies_resource() -> str:
    """Список компаний amoCRM."""
    data = client.get_companies(limit=20)
    companies = data.get("_embedded", {}).get("items", [])
    
    if not companies:
        return "Компании не найдены."
    
    result = []
    for comp in companies:
        result.append(f"- ID: {comp['id']}, Название: {comp['name']}")
    
    return "\n".join(result)


# ============================================================
# TOOLS (инструменты для изменения данных)
# ============================================================

@mcp.tool()
def create_contact(name: str, phone: str = None, email: str = None) -> str:
    """Создаёт новый контакт в amoCRM.
    
    Args:
        name: Имя контакта (обязательно)
        phone: Телефон (опционально)
        email: Email (опционально)
    """
    try:
        result = client.create_contact(name, phone, email)
        contact_id = result["_embedded"]["items"][0]["id"]
        return f"✅ Контакт создан! ID: {contact_id}, Имя: {name}"
    except Exception as e:
        return f"❌ Ошибка создания контакта: {e}"


@mcp.tool()
def update_lead_status(lead_id: int, status_id: int) -> str:
    """Обновляет статус сделки в amoCRM.
    
    Args:
        lead_id: ID сделки
        status_id: Новый статус (например, 142 — "В работе", 143 — "Успешно реализовано")
    """
    try:
        result = client.update_lead(lead_id, {"status_id": status_id})
        return f"✅ Статус сделки {lead_id} обновлён на {status_id}"
    except Exception as e:
        return f"❌ Ошибка обновления статуса: {e}"


@mcp.tool()
def add_note(entity_type: str, entity_id: int, note_text: str) -> str:
    """Добавляет заметку к сущности в amoCRM.
    
    Args:
        entity_type: Тип сущности (leads, contacts, companies)
        entity_id: ID сущности
        note_text: Текст заметки
    """
    try:
        result = client.add_note(entity_type, entity_id, note_text)
        note_id = result["_embedded"]["items"][0]["id"]
        return f"✅ Заметка добавлена! ID: {note_id}"
    except Exception as e:
        return f"❌ Ошибка добавления заметки: {e}"


@mcp.tool()
def create_task(text: str, complete_till_timestamp: int, entity_type: str = "leads", entity_id: int = None) -> str:
    """Создаёт задачу в amoCRM.
    
    Args:
        text: Текст задачи
        complete_till_timestamp: Время выполнения (Unix timestamp)
        entity_type: Тип сущности (по умолчанию "leads")
        entity_id: ID сущности (опционально)
    """
    try:
        result = client.create_task(text, complete_till_timestamp, entity_type, entity_id)
        task_id = result["_embedded"]["items"][0]["id"]
        return f"✅ Задача создана! ID: {task_id}"
    except Exception as e:
        return f"❌ Ошибка создания задачи: {e}"


# ============================================================
# PROMPTS (шаблоны для AI)
# ============================================================

@mcp.prompt()
def lead_summary(lead_id: int) -> str:
    """Генерирует сводку по сделке.
    
    Args:
        lead_id: ID сделки
    """
    try:
        lead = client.get_lead(lead_id)
        
        summary = f"""
# Сводка по сделке #{lead['id']}

**Название:** {lead['name']}
**Сумма:** {lead.get('price', 0)} ₽
**Статус ID:** {lead.get('status_id')}
**Создана:** {time.strftime('%Y-%m-%d %H:%M', time.localtime(lead.get('created_at', 0)))}
**Обновлена:** {time.strftime('%Y-%m-%d %H:%M', time.localtime(lead.get('updated_at', 0)))}

## Контакты
{lead.get('_embedded', {}).get('contacts', 'Нет контактов')}

## Задачи
{lead.get('_embedded', {}).get('tasks', 'Нет задач')}
"""
        return summary
    except Exception as e:
        return f"❌ Ошибка получения сводки: {e}"


@mcp.prompt()
def client_history(contact_id: int) -> str:
    """Генерирует историю взаимодействий с клиентом.
    
    Args:
        contact_id: ID контакта
    """
    try:
        contact = client.get_contact(contact_id)
        
        history = f"""
# История клиента #{contact['id']}

**Имя:** {contact['name']}
**Создан:** {time.strftime('%Y-%m-%d %H:%M', time.localtime(contact.get('created_at', 0)))}
**Обновлён:** {time.strftime('%Y-%m-%d %H:%M', time.localtime(contact.get('updated_at', 0)))}

## Сделки
{contact.get('_embedded', {}).get('leads', 'Нет сделок')}

## Задачи
{contact.get('_embedded', {}).get('tasks', 'Нет задач')}
"""
        return history
    except Exception as e:
        return f"❌ Ошибка получения истории: {e}"


# ============================================================
# ЗАПУСК СЕРВЕРА
# ============================================================

if __name__ == "__main__":
    log("=" * 70)
    log("🚀 Запуск MCP-сервера для amoCRM")
    log("=" * 70)
    log(f"   Домен: {client.domain}")
    log(f"   API URL: {client.base_url}")
    log(f"\n📡 Сервер готов к подключению AI-агентов")
    log(f"   Resources: 4 (contacts, leads, tasks, companies)")
    log(f"   Tools: 4 (create_contact, update_lead_status, add_note, create_task)")
    log(f"   Prompts: 2 (lead_summary, client_history)")
    log("=" * 70)
    
    # Запускаем сервер
    mcp.run(transport="stdio")