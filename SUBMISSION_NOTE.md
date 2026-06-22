# Submission note template

Live URL: `<your-render-url>`

GitHub repo: `<your-github-url>`

## Choices

- FastAPI + PostgreSQL (Neon)
- Cursor pagination on `(created_at DESC, id DESC)`
- Indexes for all-products and category-filtered queries
- Bulk seed with `execute_values` in 5k batches

## Why

Offset pagination becomes slow on deep pages and returns duplicate rows when new products are inserted at the top. Keyset pagination anchors each page to the last seen row, so inserts do not shift the reader's position.

## Improvements with more time

- Automated concurrency tests for pagination correctness
- Connection pooling and observability
- Migration tooling

## AI usage

- AI helped with boilerplate for FastAPI routes, seed batching, and the simple UI
- I validated pagination correctness and index strategy manually
- AI initially suggested offset pagination; I replaced it with cursor pagination
