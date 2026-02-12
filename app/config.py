import os
from datetime import timedelta


class Config:
    # Core secrets
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    ACCESS_CODE_HASH = os.environ.get("ACCESS_CODE_HASH", "")

    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    # CSRF
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None

    # Misc
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    CONTENT_SECURITY_POLICY = (
        "default-src 'self'; "
        "img-src 'self' data:; "
        "style-src 'self'; "
        "script-src 'self' https://cdnjs.cloudflare.com https://cdn.jsdelivr.net; "
        "base-uri 'self'; "
        "frame-ancestors 'none'; "
        "object-src 'none'; "
        "form-action 'self';"
    )
