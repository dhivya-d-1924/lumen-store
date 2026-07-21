# Deploying LUMEN (frontend + backend) to Render

This repo has two deployable pieces:
- `index.html` at the repo root — the static frontend
- `lumen-backend/` — the Django + SQLite API

`render.yaml` at the repo root deploys **both** as one Blueprint.

## Option A — One-click Blueprint (recommended)

1. Push this whole folder to a GitHub repo (must include `render.yaml` at the root).
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/lumen-store.git
   git push -u origin main
   ```
2. Render dashboard → **New → Blueprint** → connect the repo.
3. Render parses `render.yaml` and shows a preview: **two services** —
   `lumen-backend` (web service + 1GB disk) and `lumen-frontend` (static site).
4. Click **Apply**. Render builds both. The backend's `CORS_ORIGINS` is wired
   automatically to the frontend's live URL via `fromService` — you don't
   need to hand-edit anything for CORS to work.
5. When both are live:
   - Frontend: `https://lumen-frontend.onrender.com`
   - Backend:  `https://lumen-backend.onrender.com/api/products/`

That's it — no manual command entry needed with this path.

## Option B — Manual setup (two separate services, no Blueprint)

**Backend — New → Web Service:**
| Field | Value |
|---|---|
| Root Directory | `lumen-backend` |
| Runtime | Python 3 |
| Build Command | `./build.sh` |
| Start Command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |

Env vars: `SECRET_KEY` (generate), `DEBUG=False`, `DB_DIR=/var/data`,
`CORS_ORIGINS=https://<your-frontend-url>.onrender.com`, `PYTHON_VERSION=3.12.0`.
Add a disk (Disks tab, requires a paid plan): mount path `/var/data`, size `1GB`.

**Frontend — New → Static Site:**
| Field | Value |
|---|---|
| Root Directory | *(repo root — leave blank)* |
| Build Command | `true` *(nothing to build)* |
| Publish Directory | `.` |

No env vars needed for the frontend (it currently runs on mock data).

## Verifying it worked

```bash
curl https://lumen-backend.onrender.com/api/products/
curl -X POST https://lumen-backend.onrender.com/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"session_id":"x","message":"shipping info"}'
```
Open the frontend URL in a browser and confirm the site loads and the
chatbot responds.

## Free tier note

`plan: starter` is set on the backend because persistent disks require a
paid instance — Render's free web service tier can't mount one. Remove the
`disk:` block and the `DB_DIR` env var if you want to try the free tier
first; the database will just reset to the seeded demo data on every
restart/redeploy until you add the disk.
