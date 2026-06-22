"""Cursor encoding and decoding for keyset pagination."""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import HTTPException


def encode_cursor(created_at: datetime, product_id: UUID) -> str:
    return f"{created_at.isoformat()}|{product_id}"


def decode_cursor(cursor: str) -> tuple[datetime, UUID]:
    if "|" not in cursor:
        raise HTTPException(status_code=400, detail="Invalid cursor format")

    created_at_str, id_str = cursor.rsplit("|", 1)
    try:
        created_at = datetime.fromisoformat(created_at_str)
        product_id = UUID(id_str)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail="Invalid cursor value") from exc

    return created_at, product_id


def parse_optional_cursor(cursor: Optional[str]) -> tuple[Optional[datetime], Optional[UUID]]:
    if cursor is None:
        return None, None
    created_at, product_id = decode_cursor(cursor)
    return created_at, product_id
