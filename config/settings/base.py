from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("SECRET_KEY", default="insecure-dev-key")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["*"])

# The bare domain new tenants are provisioned under: a signup for
# "acme" becomes "acme.<BASE_DOMAIN>". The public schema itself (where the
# signup page lives) is served from BASE_DOMAIN with no subdomain.
BASE_DOMAIN = env("BASE_DOMAIN", default="localhost")

# False only for a deployment with no real domain yet (e.g. a bare
# internal/VM IP, where no CA can issue a certificate and subdomain-per-
# tenant routing isn't reachable anyway — see config/settings/prod.py,
# which uses this to decide whether to force HTTPS-only cookies/redirects).
USE_HTTPS = env.bool("USE_HTTPS", default=True)
_scheme = "https" if USE_HTTPS else "http"

# Every tenant lives on its own subdomain, so CSRF's same-origin check
# needs a wildcard entry — without this, every POST (login, every form
# submit) on every tenant subdomain 403s with "CSRF verification failed"
# once the site is served over HTTPS. Harmless in dev (plain HTTP same-
# origin requests don't hit this check), required in prod.
CSRF_TRUSTED_ORIGINS = env.list(
    "CSRF_TRUSTED_ORIGINS",
    default=[f"{_scheme}://*.{BASE_DOMAIN}", f"{_scheme}://{BASE_DOMAIN}"],
)

# ---------------------------------------------------------------------------
# Apps
#
# `contenttypes` must appear in both lists (django-tenants requirement).
# `auth` / `admin` / `sessions` are deliberately duplicated: the public
# schema gets its own auth tables so platform ops can log into
# admin.<domain> and manage Client/Domain records, while each tenant schema
# gets a fully isolated User table + its own tenant-scoped Django Admin at
# <tenant>.<domain>/admin/. TenantMainMiddleware switches search_path before
# any URL resolves, so no custom AdminSite subclass is needed.
#
# NOTE: `auth`/`admin`/`sessions` are deliberately NOT in SHARED_APPS, even
# though AUTH_USER_MODEL is a single global setting. django.contrib.admin's
# LogEntry model has a hard FK to AUTH_USER_MODEL ("users.User"), and
# `apps.users` only migrates in TENANT_APPS schemas — so a public-schema
# admin_logentry table would reference a users_user table that doesn't
# exist in `public`. This is a documented django-tenants constraint
# whenever the user model is tenant-scoped. Consequence: there is no
# Django Admin login on the public schema in this pass — platform ops
# provision tenants via `apps.tenants.services.provision_tenant()`
# (shell/management command). Each tenant still gets its own fully
# isolated Django Admin, which covers this pass's "full admin visibility"
# requirement for the actual CRM data.
# ---------------------------------------------------------------------------

SHARED_APPS = [
    "django_tenants",
    "apps.tenants",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "corsheaders",
    # Session has no FK to AUTH_USER_MODEL (unlike admin.LogEntry), so
    # unlike auth/admin it's safe to share — needed here because the
    # public-schema signup page uses django.contrib.messages, whose default
    # storage falls back to request.session, which needs a django_session
    # table to exist wherever SessionMiddleware runs (every schema, since
    # MIDDLEWARE is global).
    "django.contrib.sessions",
    "django.contrib.messages",
    # django_celery_beat is here, not in TENANT_APPS: the beat schedule
    # (PeriodicTask, CrontabSchedule, etc.) is platform-level config for a
    # single celery-beat process, not per-tenant data — and its models
    # have no FK to AUTH_USER_MODEL, so (unlike admin/auth) there's no
    # public-schema/tenant-schema conflict putting it here.
    "django_celery_beat",
]

TENANT_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.admin",
    "django.contrib.sessions",
    "django.contrib.messages",
    "rest_framework",
    "rest_framework_simplejwt",
    "django_filters",
    "apps.users",
    "apps.rbac",
    "apps.core",
    "apps.leads",
    "apps.accounts_contacts",
    "apps.deals",
    "apps.activities",
    "apps.webui",
    "apps.skeletons.marketing",
    "apps.skeletons.ticketing",
    "apps.skeletons.catalog_billing",
    "apps.skeletons.workflow_engine",
    "apps.skeletons.reporting",
    "apps.skeletons.notifications",
    "apps.skeletons.communication_hub",
    "apps.skeletons.integrations",
    "apps.skeletons.audit_log",
    "apps.skeletons.documents",
    "apps.skeletons.import_export",
]

INSTALLED_APPS = list(SHARED_APPS) + [app for app in TENANT_APPS if app not in SHARED_APPS]

TENANT_MODEL = "tenants.Client"
TENANT_DOMAIN_MODEL = "tenants.Domain"

MIDDLEWARE = [
    "django_tenants.middleware.main.TenantMainMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls_tenant"
PUBLIC_SCHEMA_URLCONF = "config.urls_public"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.tenants.context_processors.base_domain",
                "apps.webui.context_processors.webui_globals",
            ],
        },
    },
]

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "webui:dashboard"
LOGOUT_REDIRECT_URL = "login"

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# ---------------------------------------------------------------------------
# Database — schema-per-tenant via django-tenants
# ---------------------------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": "django_tenants.postgresql_backend",
        "NAME": env("DB_NAME", default="crm"),
        "USER": env("DB_USER", default="crm"),
        "PASSWORD": env("DB_PASSWORD", default="crm"),
        "HOST": env("DB_HOST", default="localhost"),
        "PORT": env("DB_PORT", default="5432"),
        # "prefer" is a safe dev default (works with or without SSL); set
        # DB_SSLMODE=require in prod .env when pointing at a managed/remote
        # Postgres instance (RDS, Cloud SQL, etc.) reachable over a network.
        "OPTIONS": {"sslmode": env("DB_SSLMODE", default="prefer")},
    }
}

DATABASE_ROUTERS = ("django_tenants.routers.TenantSyncRouter",)

AUTH_USER_MODEL = "users.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    # "default" backs every FileField (Document.file, ImportJob.file, ...).
    # Omitting it isn't just a missing default — Django 5's STORAGES dict
    # replaces the old single DEFAULT_FILE_STORAGE setting entirely, so
    # defining "staticfiles" without also defining "default" left file
    # uploads with no storage backend at all (InvalidStorageError).
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# DRF
# ---------------------------------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "apps.rbac.permissions.IsTenantMember",
        "apps.rbac.permissions.HasModelPermission",
    ),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.OrderingFilter",
        "rest_framework.filters.SearchFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardPagination",
    "PAGE_SIZE": 25,
}

CORS_ALLOWED_ORIGIN_REGEXES = env.list("CORS_ALLOWED_ORIGIN_REGEXES", default=[])

# ---------------------------------------------------------------------------
# Celery
# ---------------------------------------------------------------------------

CELERY_BROKER_URL = env("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default="redis://localhost:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_ALWAYS_EAGER = False
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"
