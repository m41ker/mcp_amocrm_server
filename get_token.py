"""Скрипт получения OAuth-токена для amoCRM (исправленная версия)."""

import os
import sys
import webbrowser
from dotenv import load_dotenv, set_key
import requests

load_dotenv()

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================

AMO_DOMAIN = os.getenv("AMO_DOMAIN")
AMO_CLIENT_ID = os.getenv("AMO_CLIENT_ID")
AMO_CLIENT_SECRET = os.getenv("AMO_CLIENT_SECRET")
AMO_REDIRECT_URI = os.getenv("AMO_REDIRECT_URI", "http://localhost:8080/auth/callback")

if not AMO_DOMAIN:
    print("❌ AMO_DOMAIN не задан в .env")
    sys.exit(1)
if not AMO_CLIENT_ID:
    print("❌ AMO_CLIENT_ID не задан в .env")
    sys.exit(1)
if not AMO_CLIENT_SECRET:
    print("❌ AMO_CLIENT_SECRET не задан в .env")
    sys.exit(1)

AUTH_URL = f"https://{AMO_DOMAIN}.amocrm.ru/oauth2/authorize"
TOKEN_URL = f"https://{AMO_DOMAIN}.amocrm.ru/oauth2/access_token"


def get_authorization_code():
    """Формирует URL авторизации БЕЗ mode=post_message."""
    # ВАЖНО: убрали mode=post_message — он ломает браузерную авторизацию
    auth_url = (
        f"{AUTH_URL}"
        f"?client_id={AMO_CLIENT_ID}"
        f"&redirect_uri={AMO_REDIRECT_URI}"
        f"&response_type=code"
    )
    
    print("=" * 70)
    print("🔑 Получение OAuth-токена для amoCRM")
    print("=" * 70)
    print(f"\n📋 Конфигурация:")
    print(f"   Домен: {AMO_DOMAIN}")
    print(f"   Client ID: {AMO_CLIENT_ID[:10]}...")
    print(f"   Redirect URI: {AMO_REDIRECT_URI}")
    
    print(f"\n🌐 Шаг 1: Открываю браузер для авторизации...")
    print(f"   ⚠️  Войди в amoCRM и нажми 'Разрешить'\n")
    
    webbrowser.open(auth_url)
    
    print("=" * 70)
    print("📋 Шаг 2: Скопируй код из адресной строки браузера")
    print("=" * 70)
    print("\nПосле нажатия 'Разрешить' браузер перенаправит на:")
    print(f"  {AMO_REDIRECT_URI}?code=XXXXXXX")
    print("\nСкопируй значение после 'code=' (без '&', если есть)")
    print("Пример: если URL = http://localhost:8080/auth/callback?code=abc123")
    print("        то код = abc123\n")
    
    code = input("👉 Вставь код авторизации: ").strip()
    
    if not code:
        print("❌ Код не введён. Выход.")
        sys.exit(1)
    
    return code


def exchange_code_for_tokens(code: str) -> dict:
    """Обменивает код на access_token и refresh_token."""
    print(f"\n🔄 Шаг 3: Обмен кода на токены...")
    
    payload = {
        "client_id": AMO_CLIENT_ID,
        "client_secret": AMO_CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": AMO_REDIRECT_URI,
    }
    
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "MCP-amOCRm-Server/1.0",
    }
    
    try:
        response = requests.post(
            TOKEN_URL,
            json=payload,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Ошибка запроса: {e}")
        if hasattr(e, "response") and e.response is not None:
            print(f"   Ответ сервера: {e.response.text}")
            print(f"\n💡 Возможные причины:")
            print(f"   1. Неверный Client ID или Secret")
            print(f"   2. Redirect URI не совпадает с настройками в amoCRM")
            print(f"   3. Код уже использован (он одноразовый)")
        sys.exit(1)


def save_tokens_to_env(access_token: str, refresh_token: str):
    """Сохраняет токены в .env."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    
    if not os.path.exists(env_path):
        print(f"❌ Файл .env не найден: {env_path}")
        sys.exit(1)
    
    set_key(env_path, "AMO_ACCESS_TOKEN", access_token)
    set_key(env_path, "AMO_REFRESH_TOKEN", refresh_token)
    
    print(f"   💾 Токены сохранены в {env_path}")


def main():
    code = get_authorization_code()
    tokens = exchange_code_for_tokens(code)
    
    print(f"\n✅ Токены получены!")
    print(f"   Access Token: {tokens['access_token'][:30]}...")
    print(f"   Refresh Token: {tokens['refresh_token'][:30]}...")
    print(f"   Тип: {tokens['token_type']}")
    print(f"   Истекает через: {tokens['expires_in']} сек ({tokens['expires_in'] // 3600} ч)")
    
    save_tokens_to_env(tokens["access_token"], tokens["refresh_token"])
    
    print(f"\n{'=' * 70}")
    print(f"🎉 Готово! Токены сохранены в .env")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()