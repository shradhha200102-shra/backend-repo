"""FastAPI application."""

from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import get_connection
from app.models import ProductPage
from app.pagination import encode_cursor, parse_optional_cursor
from app.repository import count_products, list_categories, list_products

app = FastAPI(
    title="Product Browser API",
    description="Browse ~200k products with fast cursor pagination and category filters.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def index() -> FileResponse:
    return FileResponse("static/index.html")


@app.get("/categories")
def categories() -> dict[str, list[str]]:
    with get_connection() as conn:
        return {"categories": list_categories(conn)}


@app.get("/products", response_model=ProductPage)
def products(
    category: Optional[str] = Query(default=None, description="Filter by category"),
    cursor: Optional[str] = Query(
        default=None,
        description="Pagination cursor from the previous page's next_cursor",
    ),
    limit: int = Query(default=20, ge=1, le=100, description="Page size"),
) -> ProductPage:
    cursor_created_at, cursor_id = parse_optional_cursor(cursor)

    with get_connection() as conn:
        rows = list_products(
            conn,
            category=category,
            cursor_created_at=cursor_created_at,
            cursor_id=cursor_id,
            limit=limit + 1,
        )

    has_more = len(rows) > limit
    page_rows = rows[:limit]

    next_cursor = None
    if has_more and page_rows:
        last = page_rows[-1]
        next_cursor = encode_cursor(last.created_at, last.id)

    return ProductPage(data=page_rows, next_cursor=next_cursor, has_more=has_more)


@app.get("/products/count")
def products_count(
    category: Optional[str] = Query(default=None, description="Filter by category"),
) -> dict[str, int]:
    with get_connection() as conn:
        return {"count": count_products(conn, category=category)}


@app.on_event("startup")
def validate_database() -> None:
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM products LIMIT 1")
    except Exception as exc:
        raise RuntimeError(
            "Database is not ready. Run: python scripts/seed.py"
        ) from exc
