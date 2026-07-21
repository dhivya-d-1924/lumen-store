"""
Django settings for config project — configured for local dev AND Render deployment.

Local: just works out of the box (SQLite in the project folder, DEBUG on).
Render: reads SECRET_KEY / DEBUG / ALLOWED_HOSTS / CORS / disk path from
        environment variables set in render.yaml — no code changes needed
        to deploy, only the env vars differ.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Core security settings — driven by env vars so the same code runs locally
# and on Render without edits. Sensible local defaults are provided.
# ---------------------------------------------------------------------------
SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-y%)cs$+$f20@okrq58z@f*gtm4e5#c7^zk8+ed%ini$4--vxb6',  # local-only fallback
)

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# Render sets RENDER_EXTERNAL_HOSTNAME automatically for every deploy — pick
# it up so you don't have to hardcode the *.onrender.com URL yourself.
ALLOWED_HOSTS = []
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
extra_hosts = os.environ.get('ALLOWED_HOSTS', '')  # comma-separated, e.g. "example.com,www.example.com"
ALLOWED_HOSTS += [h.strip() for h in extra_hosts.split(',') if h.strip()]
if DEBUG and not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ['*']  # fine for local dev only; DEBUG=False forces you to set real hosts


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'lumen_api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',   # serves static files in production
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ---------------------------------------------------------------------------
# CORS — comma-separated origins in env var CORS_ORIGINS, e.g.
# "https://your-frontend.netlify.app,https://yourdomain.com"
# Falls back to allow-all only when DEBUG is on (local dev).
# ---------------------------------------------------------------------------
cors_origins = os.environ.get('CORS_ORIGINS', '')
if cors_origins:
    origins = [o.strip() for o in cors_origins.split(',') if o.strip()]
    # fromService references in render.yaml return a bare host (e.g. "lumen-frontend.onrender.com")
    # rather than a full origin — add the scheme automatically if it's missing.
    CORS_ALLOWED_ORIGINS = [o if o.startswith('http') else f'https://{o}' for o in origins]
else:
    CORS_ALLOW_ALL_ORIGINS = DEBUG  # only wide-open locally; must set CORS_ORIGINS in production

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
}

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ---------------------------------------------------------------------------
# Database — SQLite. In production on Render, DB_DIR points at the mounted
# persistent disk (see render.yaml) so the file survives redeploys. Locally
# it just defaults to the project folder, same as before.
# ---------------------------------------------------------------------------
DB_DIR = Path(os.environ.get('DB_DIR', BASE_DIR))
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': DB_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static files — whitenoise serves these directly from the app process,
# so no separate static file host/CDN is needed on Render's free tier.
# ---------------------------------------------------------------------------
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Trust Render's HTTPS termination (it proxies to your app over HTTP internally)
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
if not DEBUG:
    CSRF_TRUSTED_ORIGINS = [f'https://{h}' for h in ALLOWED_HOSTS if h != '*']
