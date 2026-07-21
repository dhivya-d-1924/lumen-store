# LUMEN Backend — Django + SQLite (Render-ready)

## Files added for deployment
- `render.yaml` — Render Blueprint: defines the web service, env vars, and the persistent disk that keeps SQLite alive across deploys
- `build.sh` — runs on every deploy: installs deps, collects static files, migrates, seeds demo data
- `requirements.txt` — now includes `gunicorn` (app server) and `whitenoise` (serves static files without a separate CDN)
- `config/settings.py` — reads `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CORS_ORIGINS`, and `DB_DIR` from environment variables, with safe local-dev defaults. No code changes needed between local and Render — only the env vars differ.

## Deploy to Render — step by step

1. **Push this `lumen-backend` folder to its own GitHub repo** (Render deploys from Git, not from a zip upload).
   ```bash
   cd lumen-backend
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/lumen-backend.git
   git push -u origin main
   ```

2. **In the Render dashboard:** New → Blueprint → connect the repo. Render reads `render.yaml` automatically and shows you the service it's about to create (web service + 1GB disk).

3. **Before clicking deploy**, edit the `CORS_ORIGINS` value in `render.yaml` (or set it directly in the Render dashboard's Environment tab after creating the service) to your actual frontend URL, e.g.:
   ```
   CORS_ORIGINS = https://your-site.netlify.app
   ```

4. **Deploy.** Render will:
   - Install dependencies
   - Run `collectstatic`, `migrate`, and `seed_data` (via `build.sh`)
   - Start the app with `gunicorn config.wsgi:application`

5. **Verify it's live:**
   ```
   https://lumen-backend.onrender.com/api/products/
   https://lumen-backend.onrender.com/api/categories/
   ```
   POST to `/api/chat/` with `{"session_id":"x","message":"shipping info"}` to test the chatbot endpoint.

6. **Admin access:** visit `/admin/` and log in with the seeded demo account (`demo` / `demo1234`), or create your own:
   ```bash
   # Render dashboard -> your service -> Shell tab
   python manage.py createsuperuser
   ```

## About the persistent disk

`render.yaml` requests a 1GB disk mounted at `/var/data`, and `DB_DIR` points
`db.sqlite3` there. This is what makes the database survive restarts and
redeploys. **Persistent disks require a paid instance type** (`plan: starter`
in `render.yaml`) — Render's free web service tier can't mount one. If you
want to stay on the free tier for testing, remove the `disk:` block and the
`DB_DIR` env var; the app still works, but the database resets to the seeded
demo data every time the service restarts or redeploys.

For anything beyond a demo/personal project, the standard next step is
switching to Render's managed Postgres (a free instance is available) —
since this uses Django's ORM throughout, that's a `DATABASES` config change,
not a code rewrite.

## Local development (unchanged)

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
Locally, `DEBUG` defaults to `True`, `ALLOWED_HOSTS` defaults to `*`, and
`db.sqlite3` lives right in the project folder — nothing extra to configure.

## Endpoints reference

| Method | Endpoint                                                    | Purpose                          |
|--------|--------------------------------------------------------------|-----------------------------------|
| GET    | `/api/products/?category=&max_price=&size=&sort=`           | Filtered product list             |
| GET    | `/api/products/{id}/`                                        | Product detail + reviews          |
| GET    | `/api/categories/`                                            | Category list                     |
| GET    | `/api/orders/` (auth)                                         | Order history                     |
| GET/POST/DELETE | `/api/addresses/` (auth)                            | Saved addresses                   |
| GET/POST/DELETE | `/api/wishlist/` (auth)                             | Wishlist                          |
| POST   | `/api/chat/`                                                  | Rule-based chatbot (mirrors frontend `chatbotRules`) |
