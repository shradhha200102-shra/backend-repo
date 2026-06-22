"""Pydantic response models."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: UUID
    name: str
    category: str
    price: Decimal = Field(json_schema_extra={"example": "29.99"})
    created_at: datetime
    updated_at: datetime


class ProductPage(BaseModel):
    data: list[Product]
    next_cursor: Optional[str] = None
    has_more: bool
