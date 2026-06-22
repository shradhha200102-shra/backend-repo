"""Product queries with cursor-based pagination."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from app.db import use_sqlite
from app.models import Product


def _adapt_query(query: str) -> str:
    return query.replace("%s", "?") if use_sqlite() else query


def _value(value: Any) -> Any:
    if use_sqlite() and isinstance(value, datetime):
        return value.isoformat()
    if use_sqlite() and isinstance(value, UUID):
        return str(value)
    return value


def _row_to_product(row: Any) -> Product:
    if hasattr(row, "keys"):
        return Product(
            id=row["id"],
            name=row["name"],
            category=row["category"],
            price=row["price"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
    return Product(
        id=row[0],
        name=row[1],
        category=row[2],
        price=row[3],
        created_at=row[4],
        updated_at=row[5],
    )


def list_products(
    conn: Any,
    *,
    category: Optional[str],
    cursor_created_at: Optional[datetime],
    cursor_id: Optional[UUID],
    limit: int,
) -> list[Product]:
    params: list[Any] = []
    where_clauses: list[str] = []

    if category is not None:
        where_clauses.append("category = %s")
        params.append(category)

    if cursor_created_at is not None and cursor_id is not None:
        where_clauses.append("(created_at, id) < (%s, %s)")
        params.extend([cursor_created_at, cursor_id])

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    query = f"""
        SELECT id, name, category, price, created_at, updated_at
        FROM products
        {where_sql}
        ORDER BY created_at DESC, id DESC
        LIMIT %s
    """
    params.append(limit)
    params = [_value(p) for p in params]

    cur = conn.cursor()
    cur.execute(_adapt_query(query), params)
    rows = cur.fetchall()

    return [_row_to_product(row) for row in rows]


def list_categories(conn: Any) -> list[str]:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT category
        FROM products
        GROUP BY category
        ORDER BY category
        """
    )
    return [row[0] for row in cur.fetchall()]


def count_products(conn: Any, *, category: Optional[str] = None) -> int:
    if category is None:
        query = "SELECT COUNT(*) FROM products"
        params: list[Any] = []
    else:
        query = "SELECT COUNT(*) FROM products WHERE category = %s"
        params = [category]

    cur = conn.cursor()
    cur.execute(_adapt_query(query), params)
    row = cur.fetchone()
    return int(row[0]) if row else 0
