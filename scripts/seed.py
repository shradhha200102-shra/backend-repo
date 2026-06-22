"""Create schema and seed products."""

from __future__ import annotations

import os
import random
import sqlite3
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

TOTAL = int(os.getenv("SEED_TOTAL", "200000"))
BATCH_SIZE = 5_000
CATEGORIES = [
    "electronics",
    "clothing",
    "books",
    "home",
    "sports",
    "toys",
    "food",
    "beauty",
]
NAMES = ["Widget", "Gadget", "Item", "Product", "Thing", "Bundle", "Kit", "Pack"]


def use_sqlite() -> bool:
    return os.getenv("USE_SQLITE", "").lower() in {"1", "true", "yes"}


def sqlite_path() -> Path:
    return Path(os.getenv("SQLITE_PATH", "local.db"))


def get_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if not url and not use_sqlite():
        print("Set DATABASE_URL or USE_SQLITE=1", file=sys.stderr)
        sys.exit(1)
    if url and url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url or ""


def run_schema(conn, *, sqlite_mode: bool) -> None:
    schema_name = "schema_sqlite.sql" if sqlite_mode else "schema.sql"
    schema_path = Path(__file__).with_name(schema_name)
    sql = schema_path.read_text(encoding="utf-8")
    if sqlite_mode:
        conn.executescript(sql)
    else:
        with conn.cursor() as cur:
            cur.execute(sql)
    conn.commit()
    print("Schema applied.")


def generate_batch(start_idx: int, size: int) -> list[tuple]:
    now = datetime.now(timezone.utc)
    rows: list[tuple] = []

    for offset in range(size):
        idx = start_idx + offset
        created_at = now - timedelta(seconds=idx)
        created = created_at.isoformat()
        rows.append(
            (
                str(uuid.uuid4()),
                f"{random.choice(NAMES)}-{idx % 1000}",
                random.choice(CATEGORIES),
                round(random.uniform(1, 500), 2),
                created,
                created,
            )
        )

    return rows


def seed_products(conn, *, sqlite_mode: bool) -> None:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM products")
    existing = int(cur.fetchone()[0])
    if existing >= TOTAL:
        print(f"Database already has {existing:,} products. Skipping seed.")
        return
    if existing > 0:
        print(f"Found {existing:,} existing products. Clearing before seed.")
        cur.execute("DELETE FROM products")
        conn.commit()

    insert_sql = """
        INSERT INTO products (id, name, category, price, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    postgres_insert_sql = """
        INSERT INTO products (id, name, category, price, created_at, updated_at)
        VALUES %s
    """

    inserted = 0
    for start in range(0, TOTAL, BATCH_SIZE):
        batch = generate_batch(start, min(BATCH_SIZE, TOTAL - start))
        if sqlite_mode:
            cur.executemany(insert_sql, batch)
        else:
            from psycopg.extras import execute_values

            execute_values(cur, postgres_insert_sql, batch, page_size=BATCH_SIZE)
        conn.commit()
        inserted += len(batch)
        print(f"Inserted {inserted:,}/{TOTAL:,}")

    print("Seed complete.")


def main() -> None:
    get_database_url()
    if use_sqlite():
        path = sqlite_path()
        print(f"Using local SQLite database: {path}")
        conn = sqlite3.connect(path)
        try:
            run_schema(conn, sqlite_mode=True)
            seed_products(conn, sqlite_mode=True)
        finally:
            conn.close()
        return

    import psycopg

    with psycopg.connect(get_database_url()) as conn:
        run_schema(conn, sqlite_mode=False)
        seed_products(conn, sqlite_mode=False)


if __name__ == "__main__":
    main()
