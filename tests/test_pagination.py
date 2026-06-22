"""Tests for cursor pagination helpers."""

from datetime import datetime, timezone
from uuid import UUID

import pytest
from fastapi import HTTPException

from app.pagination import decode_cursor, encode_cursor


def test_encode_decode_roundtrip() -> None:
    created_at = datetime(2025, 6, 22, 10, 0, tzinfo=timezone.utc)
    product_id = UUID("12345678-1234-5678-1234-567812345678")

    cursor = encode_cursor(created_at, product_id)
    decoded_created_at, decoded_id = decode_cursor(cursor)

    assert decoded_created_at == created_at
    assert decoded_id == product_id


def test_decode_invalid_cursor() -> None:
    with pytest.raises(HTTPException):
        decode_cursor("not-a-valid-cursor")
