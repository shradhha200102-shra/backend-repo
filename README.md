# Product Browser (CodeVector Take-Home)

Small FastAPI backend for browsing ~200,000 products with fast cursor pagination, category filtering, and stable paging while new products are inserted.

## What I chose and why

- **FastAPI + PostgreSQL**: simple API, automatic OpenAPI docs, and Postgres handles 200k rows easily with the right indexes.
- **Cursor (keyset) pagination** on `(created_at DESC, id DESC)`: avoids slow large `OFFSET` scans and prevents duplicate/missed rows when new products are inserted at the top while someone is browsing.
- **Immutable sort key**: list order uses `created_at` only. `updated_at` is stored for display but does not reorder rows, so pagination stays stable.
- **Bulk seed script**: inserts 200k rows in batches of 5,000 using `execute_values`, not one row at a time.

## API

- `GET /health`
- `GET /products?limit=20&category=books&cursor=<created_at|id>`
- `GET /products/count?category=books`
- `GET /categories`
- `GET /` simple browse UI
- `GET /docs` Swagger UI

### Pagination

Request the first page without a cursor. Use `next_cursor` from the response for the next page.

Cursor format: `2025-06-22T10:15:30+00:00|<uuid>`

The query uses:

```sql
WHERE (created_at, id) < ($cursor_created_at, $cursor_id)
ORDER BY created_at DESC, id DESC
LIMIT 21
```

Fetching `limit + 1` rows tells the API whether another page exists.

## Local setup

1. Create a PostgreSQL database (Neon/Supabase/local Postgres).
2. Copy env file and set your connection string:

```bash
cp .env.example .env
```

3. Install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

4. Create schema and seed data:

```bash
python scripts/seed.py
```

5. Run the API:

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` for the UI or `http://127.0.0.1:8000/docs` for Swagger.

## Deploy (Render + Neon)

1. Push this repo to GitHub.
2. Create a Neon PostgreSQL database and copy the connection string.
3. Run `python scripts/seed.py` locally against the Neon `DATABASE_URL` once.
4. Create a Render Web Service from the repo.
5. Set `DATABASE_URL` in Render environment variables.
6. Use start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

`render.yaml` is included for convenience.

## Indexes

```sql
CREATE INDEX idx_products_created_id
  ON products (created_at DESC, id DESC);

CREATE INDEX idx_products_category_created_id
  ON products (category, created_at DESC, id DESC);
```

Use `EXPLAIN ANALYZE` on `/products` queries to confirm index scans.

## Correctness under changing data

If 50 new products are inserted while a user is on page 1:

- New products appear at the top for new visitors.
- The user's `next_cursor` still points after the last item they saw.
- Page 2 continues from the correct position with no duplicates and no skipped rows.

This holds for inserts at the top. Sorting by immutable `created_at` avoids reordering when `updated_at` changes.

## What I'd improve with more time

- Integration tests that paginate while inserting rows concurrently
- Connection pooling (`psycopg2.pool` or async SQLAlchemy)
- Rate limiting and structured logging
- Separate migration tool instead of running SQL from the seed script
- Optional `If-None-Match` caching for category list

## AI usage

- AI helped scaffold FastAPI route structure, the seed batching pattern, and the simple HTML UI.
- I chose cursor pagination and index design myself because offset pagination fails under concurrent inserts.
- I reviewed tuple comparison semantics in Postgres and rejected suggestions that sorted by `updated_at` for pagination.

## Project structure

```text
app/
  main.py          # routes
  repository.py    # SQL queries
  pagination.py    # cursor encode/decode
  models.py        # response models
  db.py            # database connection
scripts/
  schema.sql
  seed.py
static/
  index.html
```
