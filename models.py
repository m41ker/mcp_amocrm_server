"""Pydantic-модели для валидации данных amoCRM."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ContactModel(BaseModel):
    """Модель контакта amoCRM."""
    id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = None
    email: Optional[str] = None
    created_at: Optional[int] = None
    updated_at: Optional[int] = None


class LeadModel(BaseModel):
    """Модель сделки (лида) amoCRM."""
    id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=255)
    price: Optional[int] = None
    status_id: Optional[int] = None
    pipeline_id: Optional[int] = None
    created_at: Optional[int] = None
    updated_at: Optional[int] = None


class TaskModel(BaseModel):
    """Модель задачи amoCRM."""
    id: Optional[int] = None
    text: str = Field(..., min_length=1, max_length=500)
    complete_till: int  # Unix timestamp
    entity_type: Optional[str] = "leads"
    entity_id: Optional[int] = None
    is_completed: Optional[bool] = False


class NoteModel(BaseModel):
    """Модель заметки amoCRM."""
    id: Optional[int] = None
    entity_id: int
    note_type: int = 4  # Обычная заметка
    text: str = Field(..., min_length=1)


class CompanyModel(BaseModel):
    """Модель компании amoCRM."""
    id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=255)
    created_at: Optional[int] = None
    updated_at: Optional[int] = None