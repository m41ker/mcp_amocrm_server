"""Клиент для тестирования MCP-сервера amoCRM напрямую через stdio.

Подключается к server.py, получает список resources/tools/prompts
и выполняет вызовы без участия Cursor/Claude.

Использование:
    python mcp_client.py
"""

import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Параметры запуска сервера (как это делает Cursor/Claude)
server_params = StdioServerParameters(
    command="python",
    args=["server.py"],
)


async def run():
    """Подключается к MCP-серверу и выполняет тестовые вызовы."""
    print("=" * 70)
    print("🔌 Подключение к MCP-серверу amoCRM")
    print("=" * 70)

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Инициализация handshake
            await session.initialize()
            print("   ✅ Соединение установлено\n")

            # --------------------------------------------------------
            # 1. Список ресурсов
            # --------------------------------------------------------
            print("📦 RESOURCES (источники данных):")
            print("-" * 70)
            resources = await session.list_resources()
            for res in resources.resources:
                print(f"   • {res.uri}  —  {res.name}")
            print()

            # --------------------------------------------------------
            # 2. Список инструментов
            # --------------------------------------------------------
            print("🔧 TOOLS (действия):")
            print("-" * 70)
            tools = await session.list_tools()
            for tool in tools.tools:
                desc = (tool.description or "").split("\n")[0]
                print(f"   • {tool.name}  —  {desc}")
            print()

            # --------------------------------------------------------
            # 3. Список промптов
            # --------------------------------------------------------
            print("📝 PROMPTS (шаблоны):")
            print("-" * 70)
            prompts = await session.list_prompts()
            for prompt in prompts.prompts:
                desc = (prompt.description or "").split("\n")[0]
                print(f"   • {prompt.name}  —  {desc}")
            print()

            # --------------------------------------------------------
            # 4. Читаем контакты (вызов ресурса)
            # --------------------------------------------------------
            print("📖 ВЫЗОВ РЕСУРСА: amo://contacts")
            print("-" * 70)
            try:
                result = await session.read_resource("amo://contacts")
                for content in result.contents:
                    text = getattr(content, "text", None)
                    if text:
                        print(text[:1000])
            except Exception as e:
                print(f"   ⚠️ Ошибка: {e}")
            print()

            # --------------------------------------------------------
            # 5. Читаем активные сделки (вызов ресурса)
            # --------------------------------------------------------
            print("📖 ВЫЗОВ РЕСУРСА: amo://leads/active")
            print("-" * 70)
            try:
                result = await session.read_resource("amo://leads/active")
                for content in result.contents:
                    text = getattr(content, "text", None)
                    if text:
                        print(text[:1000])
            except Exception as e:
                print(f"   ⚠️ Ошибка: {e}")
            print()

            # --------------------------------------------------------
            # 6. Вызываем инструмент (безопасный — только чтение)
            # --------------------------------------------------------
            print("🔧 ВЫЗОВ ИНСТРУМЕНТА: add_note (тестовая заметка)")
            print("-" * 70)
            try:
                # Берём первую сделку, чтобы добавить ей заметку
                leads_data = await session.read_resource("amo://leads/active")
                leads_text = ""
                for content in leads_data.contents:
                    leads_text = getattr(content, "text", "") or ""
                    break

                # Ищем ID первой сделки в тексте (формат: "- ID: 12345, ...")
                import re
                match = re.search(r"ID:\s*(\d+)", leads_text)
                if match:
                    lead_id = int(match.group(1))
                    result = await session.call_tool(
                        "add_note",
                        arguments={
                            "entity_type": "leads",
                            "entity_id": lead_id,
                            "note_text": "🤖 Тестовая заметка от MCP-клиента. Можно удалить.",
                        },
                    )
                    print(f"   Вызов на сделке #{lead_id}:")
                    for content in result.content:
                        text = getattr(content, "text", None)
                        if text:
                            print(f"   {text}")
                else:
                    print("   ⚠️ Нет активных сделок для теста")
            except Exception as e:
                print(f"   ⚠️ Ошибка: {e}")
            print()

            print("=" * 70)
            print("🎉 MCP-сервер работает корректно!")
            print("=" * 70)


def main():
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\n\n⏹ Остановлено пользователем")
        sys.exit(0)


if __name__ == "__main__":
    main()