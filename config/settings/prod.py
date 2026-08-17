from .base import *  # noqa: F401,F403
from .base import BASE_DOMAIN, USE_HTTPS, env

# No default here, deliberately — base.py's SECRET_KEY falls back to
# "insecure-dev-key" if unset, which is fine for dev but must be a hard
# failure in prod rather than silently running with a known key. Re-reading
# it here with no default makes an unset SECRET_KEY raise on startup.
SECRET_KEY = env("SECRET_KEY")

DEBUG = False
# Defaults from BASE_DOMAIN (leading-dot = the bare domain + every
# subdomain) so ALLOWED_HOSTS can't silently drift out of sync with the
# domain tenants are actually provisioned under; override via env for
# extra hosts (e.g. a staging domain) without losing this default.
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[f".{BASE_DOMAIN}"])

# Everything below is gated on USE_HTTPS (base.py, default True) rather
# than hardcoded — a deployment with no domain yet (a bare server IP, no
# CA can issue it a certificate) needs DEBUG=False and everything else
# below without also forcing HTTPS, which would either infinite-redirect
# or silently drop cookies since the browser never actually got HTTPS.
SECURE_SSL_REDIRECT = USE_HTTPS
SESSION_COOKIE_SECURE = USE_HTTPS
CSRF_COOKIE_SECURE = USE_HTTPS

if USE_HTTPS:
    # Required behind any reverse proxy (nginx, a load balancer, etc.)
    # that terminates TLS and forwards plain HTTP internally: without
    # this, Django can never see the request as "secure" and
    # SECURE_SSL_REDIRECT above causes an infinite redirect loop. The
    # proxy MUST set this header itself (nginx:
    # `proxy_set_header X-Forwarded-Proto $scheme;`) — trusting it
    # without that guarantee lets a client fake HTTPS by setting the header.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

SENTRY_DSN = env("SENTRY_DSN", default="")
if SENTRY_DSN:
    import sentry_sdk

    sentry_sdk.init(dsn=SENTRY_DSN, traces_sample_rate=0.1)

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
