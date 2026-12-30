"""Конфигурация MCP-сервера для amoCRM."""

import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
load_dotenv()

# ============================================================
# AMOCRM КОНФИГУРАЦИЯ
# ============================================================

AMO_DOMAIN = os.getenv("AMO_DOMAIN")
AMO_CLIENT_ID = os.getenv("AMO_CLIENT_ID")
AMO_CLIENT_SECRET = os.getenv("AMO_CLIENT_SECRET")
AMO_REDIRECT_URI = os.getenv("AMO_REDIRECT_URI", "http://localhost:8080/auth/callback")
AMO_ACCESS_TOKEN = os.getenv("AMO_ACCESS_TOKEN")
AMO_REFRESH_TOKEN = os.getenv("AMO_REFRESH_TOKEN")

# Базовый URL API amoCRM
AMO_API_BASE_URL = f"https://{AMO_DOMAIN}.amocrm.ru/api/v4"

# ============================================================
# ПРОВЕРКА ОБЯЗАТЕЛЬНЫХ ПОЛЕЙ
# ============================================================

def check_config():
    """Проверяет, что все обязательные поля заполнены."""
    required = {
        "AMO_DOMAIN": AMO_DOMAIN,
        "AMO_CLIENT_ID": AMO_CLIENT_ID,
        "AMO_CLIENT_SECRET": AMO_CLIENT_SECRET,
        "AMO_ACCESS_TOKEN": AMO_ACCESS_TOKEN,
        "AMO_REFRESH_TOKEN": AMO_REFRESH_TOKEN,
    }
    
    missing = [key for key, value in required.items() if not value]
    
    if missing:
        print("❌ Отсутствуют обязательные переменные окружения:")
        for key in missing:
            print(f"   - {key}")
        print("\n💡 Запусти python get_token.py для получения токенов")
        return False
    
    return True