"""Клиент для работы с amoCRM API v4.

Автоматически обновляет access_token при истечении (401 ошибка).
Использует refresh_token для получения новой пары токенов.

ВАЖНО: все print() идут в stderr, чтобы не ломать MCP stdio-транспорт.
"""

import os
import sys
import time
import requests
from dotenv import set_key
from config import (
    AMO_DOMAIN,
    AMO_CLIENT_ID,
    AMO_CLIENT_SECRET,
    AMO_API_BASE_URL,
    AMO_ACCESS_TOKEN,
    AMO_REFRESH_TOKEN,
)


def log(msg: str):
    """Выводит сообщение в stderr (безопасно для MCP stdio)."""
    print(msg, file=sys.stderr, flush=True)


class AmoCRMClient:
    """Клиент для amoCRM API с автоматическим обновлением токенов."""
    
    def __init__(self):
        self.domain = AMO_DOMAIN
        self.client_id = AMO_CLIENT_ID
        self.client_secret = AMO_CLIENT_SECRET
        self.access_token = AMO_ACCESS_TOKEN
        self.refresh_token = AMO_REFRESH_TOKEN
        self.base_url = AMO_API_BASE_URL
        self.token_expires_at = 0  # Время истечения токена (timestamp)
        
        # Заголовки для запросов
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "User-Agent": "MCP-amOCRm-Server/1.0",
        }
    
    def _is_token_expired(self) -> bool:
        """Проверяет, истёк ли токен."""
        return time.time() >= self.token_expires_at
    
    def _refresh_access_token(self):
        """Обновляет access_token через refresh_token."""
        log("Token expired. Refreshing via refresh_token...")
        
        url = f"https://{self.domain}.amocrm.ru/oauth2/access_token"
        
        payload = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
            "redirect_uri": "http://localhost:8080/auth/callback",
        }
        
        try:
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            tokens = response.json()
            
            # Обновляем токены
            self.access_token = tokens["access_token"]
            self.refresh_token = tokens["refresh_token"]
            self.token_expires_at = time.time() + tokens["expires_in"] - 60  # Запас 60 сек
            
            # Обновляем заголовки
            self.headers["Authorization"] = f"Bearer {self.access_token}"
            
            # Сохраняем в .env
            env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
            set_key(env_path, "AMO_ACCESS_TOKEN", self.access_token)
            set_key(env_path, "AMO_REFRESH_TOKEN", self.refresh_token)
            
            log(f"Token refreshed. Expires in {tokens['expires_in'] // 3600}h")
            
        except requests.exceptions.RequestException as e:
            log(f"ERROR: Failed to refresh token: {e}")
            raise
    
    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        """Выполняет запрос к API с автоматическим обновлением токена."""
        url = f"{self.base_url}{endpoint}"
        
        # Если токен истёк — обновляем
        if self._is_token_expired():
            self._refresh_access_token()
        
        # Первый запрос (timeout=60 секунд вместо 30)
        try:
            response = requests.request(
                method,
                url,
                headers=self.headers,
                timeout=60,  # Увеличили с 30 до 60
                **kwargs,
            )
        except requests.exceptions.Timeout:
            log(f"TIMEOUT: Request to {endpoint} timed out after 60s")
            raise
        
        # Если 401 — токен истёк, обновляем и повторяем
        if response.status_code == 401:
            self._refresh_access_token()
            response = requests.request(
                method,
                url,
                headers=self.headers,
                timeout=60,
                **kwargs,
            )
        
        response.raise_for_status()
        return response.json()
    
    # ============================================================
    # МЕТОДЫ ДЛЯ РАБОТЫ С СУЩНОСТЯМИ
    # ============================================================
    
    def get_contacts(self, limit: int = 5, page: int = 1) -> dict:
        """Получает список контактов (по умолчанию 5, чтобы не таймаутить)."""
        return self._request("GET", "/contacts", params={"limit": limit, "page": page})
    
    def get_contact(self, contact_id: int) -> dict:
        """Получает контакт по ID."""
        return self._request("GET", f"/contacts/{contact_id}")
    
    def create_contact(self, name: str, phone: str = None, email: str = None) -> dict:
        """Создаёт новый контакт."""
        contact = {"name": name}
        
        custom_fields = []
        if phone:
            custom_fields.append({"field_id": 1143033, "values": [{"value": phone}]})
        if email:
            custom_fields.append({"field_id": 1143035, "values": [{"value": email}]})
        
        if custom_fields:
            contact["custom_fields_values"] = custom_fields
        
        payload = [{"name": contact["name"]}]
        if custom_fields:
            payload[0]["custom_fields_values"] = custom_fields
        
        return self._request("POST", "/contacts", json=payload)
    
    def get_leads(self, status: str = None, limit: int = 5, page: int = 1) -> dict:
        """Получает список сделок (лидов)."""
        params = {"limit": limit, "page": page}
        if status:
            params["filter[status_id]"] = status
        return self._request("GET", "/leads", params=params)
    
    def get_lead(self, lead_id: int) -> dict:
        """Получает сделку по ID."""
        return self._request("GET", f"/leads/{lead_id}")
    
    def update_lead(self, lead_id: int, data: dict) -> dict:
        """Обновляет сделку."""
        payload = [data]
        return self._request("PATCH", f"/leads/{lead_id}", json=payload)
    
    def get_tasks(self, task_type: str = None, limit: int = 5, page: int = 1) -> dict:
        """Получает список задач."""
        params = {"limit": limit, "page": page}
        if task_type:
            params["filter[task_type]"] = task_type
        return self._request("GET", "/tasks", params=params)
    
    def create_task(self, text: str, complete_till: int, entity_type: str = "leads", entity_id: int = None) -> dict:
        """Создаёт задачу."""
        task = {
            "text": text,
            "complete_till": complete_till,
            "entity_type": entity_type,
        }
        
        if entity_id:
            task["entity_id"] = entity_id
        
        payload = [task]
        return self._request("POST", "/tasks", json=payload)
    
    def get_notes(self, entity_type: str = "leads", entity_id: int = None, limit: int = 5) -> dict:
        """Получает заметки."""
        params = {"limit": limit}
        endpoint = f"/{entity_type}/{entity_id}/notes" if entity_id else "/notes"
        return self._request("GET", endpoint, params=params)
    
    def add_note(self, entity_type: str, entity_id: int, note_text: str) -> dict:
        """Добавляет заметку к сущности."""
        payload = [{
            "entity_id": entity_id,
            "note_type": 4,  # Обычная заметка
            "params": {"text": note_text},
        }]
        return self._request("POST", f"/{entity_type}/{entity_id}/notes", json=payload)
    
    def get_companies(self, limit: int = 5, page: int = 1) -> dict:
        """Получает список компаний."""
        return self._request("GET", "/companies", params={"limit": limit, "page": page})
    
    def get_account_info(self) -> dict:
        """Получает информацию о текущем аккаунте."""
        return self._request("GET", "/account")