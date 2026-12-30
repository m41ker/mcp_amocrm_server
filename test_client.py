"""Тесты интеграции с amoCRM API."""

from amo_client import AmoCRMClient
from config import check_config
import time


def test_account_info():
    """Тест получения информации об аккаунте."""
    print("\n🧪 Тест: Получение информации об аккаунте...")
    
    client = AmoCRMClient()
    info = client.get_account_info()
    
    print(f"   ✅ Аккаунт: {info.get('name')}")
    print(f"   ✅ Пользователь: {info.get('current_user', {}).get('name')}")
    print(f"   ✅ Валюта: {info.get('currency')}")
    
    return True


def test_get_contacts():
    """Тест получения списка контактов."""
    print("\n🧪 Тест: Получение списка контактов...")
    
    client = AmoCRMClient()
    data = client.get_contacts(limit=5)
    contacts = data.get("_embedded", {}).get("items", [])
    
    print(f"   ✅ Найдено контактов: {len(contacts)}")
    
    if contacts:
        print(f"   📋 Первый контакт: {contacts[0]['name']}")
    
    return True


def test_get_leads():
    """Тест получения списка сделок."""
    print("\n🧪 Тест: Получение списка сделок...")
    
    client = AmoCRMClient()
    data = client.get_leads(limit=5)
    leads = data.get("_embedded", {}).get("items", [])
    
    print(f"   ✅ Найдено сделок: {len(leads)}")
    
    if leads:
        print(f"   📋 Первая сделка: {leads[0]['name']}")
    
    return True


def test_get_tasks():
    """Тест получения списка задач."""
    print("\n🧪 Тест: Получение списка задач...")
    
    client = AmoCRMClient()
    data = client.get_tasks(limit=5)
    tasks = data.get("_embedded", {}).get("items", [])
    
    print(f"   ✅ Найдено задач: {len(tasks)}")
    
    return True


def test_get_companies():
    """Тест получения списка компаний."""
    print("\n🧪 Тест: Получение списка компаний...")
    
    client = AmoCRMClient()
    data = client.get_companies(limit=5)
    companies = data.get("_embedded", {}).get("items", [])
    
    print(f"   ✅ Найдено компаний: {len(companies)}")
    
    if companies:
        print(f"   📋 Первая компания: {companies[0]['name']}")
    
    return True


def main():
    print("=" * 70)
    print("🧪 Тестирование интеграции с amoCRM API")
    print("=" * 70)
    
    # Проверяем конфигурацию
    if not check_config():
        print("\n❌ Конфигурация не заполнена. Запусти python get_token.py")
        return
    
    # Запускаем тесты
    tests = [
        test_account_info,
        test_get_contacts,
        test_get_leads,
        test_get_tasks,
        test_get_companies,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"📊 Результаты: {passed} пройдено, {failed} провалено")
    print("=" * 70)
    
    if failed == 0:
        print("\n🎉 Все тесты пройдены! Интеграция работает.")
    else:
        print(f"\n⚠️ {failed} тест(ов) провалено. Проверь токены и настройки.")


if __name__ == "__main__":
    main()