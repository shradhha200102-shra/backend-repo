# Deploy guide — Render + Neon (free tier)

Follow these steps in order. Total time: ~15 minutes.

---

## Step 1: Create Neon database (free)

1. Go to https://neon.tech and sign up (no credit card).
2. Create a project → copy the **connection string**.
3. It looks like:
   ```
   postgresql://user:pass@ep-xxx.region.aws.neon.tech/neondb?sslmode=require
   ```

---

## Step 2: Seed the production database

Run once from your machine (uses your Neon URL):

```powershell
cd C:\Users\Mayank\Projects\codevector-product-browser
.\.venv\Scripts\activate

$env:USE_SQLITE = "0"
$env:DATABASE_URL = "postgresql://YOUR_NEON_CONNECTION_STRING"
$env:SEED_TOTAL = "200000"

pip install "psycopg[binary]==3.2.13"
python scripts\seed.py
```

Wait ~1–2 minutes for 200k rows to insert.

---

## Step 3: Push code to GitHub

```powershell
cd C:\Users\Mayank\Projects\codevector-product-browser

git add .
git commit -m "Product browser API with cursor pagination"
git branch -M main

# Create a new repo on github.com, then:
git remote add origin https://github.com/YOUR_USERNAME/codevector-product-browser.git
git push -u origin main
```

---

## Step 4: Deploy on Render (free)

1. Go to https://render.com and sign up (GitHub login works).
2. **New +** → **Web Service** → connect your GitHub repo.
3. Settings:
   - **Name:** `codevector-product-browser`
   - **Runtime:** Python 3
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan:** Free
4. **Environment variables:**
   - `DATABASE_URL` = your Neon connection string (same as Step 2)
   - Do **not** set `USE_SQLITE` (Postgres is used by default)
5. Click **Create Web Service**.

Render reads `render.yaml` automatically if you use **Blueprint** deploy instead.

---

## Step 5: Verify live deployment

After deploy finishes (~3–5 min):

- `https://YOUR-APP.onrender.com/health` → `{"status":"ok"}`
- `https://YOUR-APP.onrender.com/products?limit=5` → JSON products
- `https://YOUR-APP.onrender.com/` → browse UI
- `https://YOUR-APP.onrender.com/docs` → Swagger

---

## Step 6: Submit to CodeVector

Email **siddharth@codevector.in** with:

1. Live URL (Render)
2. GitHub repo link
3. Short note from `SUBMISSION_NOTE.md`

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Deploy fails on startup | Seed Neon first (Step 2). App checks for `products` table. |
| `ModuleNotFoundError: psycopg` | Render uses Python 3.12 via `runtime.txt`. Re-deploy. |
| Slow first request | Render free tier sleeps after 15 min idle. First hit wakes it (~30s). |
| Empty products | Re-run `python scripts\seed.py` with Neon `DATABASE_URL`. |

---

## Quick re-deploy

Push to `main` on GitHub → Render auto-redeploys.
