#!/usr/bin/env bash
# Render runs this once per deploy, before starting the server.
set -o errexit

pip install -r requirements.txt

# Persistent disk (mounted at $DB_DIR by render.yaml) may not exist on the
# very first deploy — make sure it's there before Django tries to open it.
mkdir -p "${DB_DIR:-.}"

python manage.py collectstatic --no-input
python manage.py migrate

# Only seed demo data if the database is empty (first deploy) — safe to
# run on every deploy since seed_data uses get_or_create everywhere.
python manage.py seed_data
