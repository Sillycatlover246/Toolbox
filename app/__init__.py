import os
from flask import Flask, request
from .config import Config
from .extensions import limiter, csrf


def create_app():
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(Config)

    # Optional: load .env locally (do NOT rely on this in production)
    # python-dotenv is used via Flask CLI automatically if FLASK_ENV etc is set,
    # but we'll keep app clean and rely on environment variables.

    _validate_required_config(app)

    # Extensions
    limiter.init_app(app)
    csrf.init_app(app)

    # Blueprints
    from .auth.routes import auth_bp
    from .tools.routes import tools_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(tools_bp)

    # Security headers
    @app.after_request
    def add_security_headers(resp):
        # Basic hardening
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        # CSP
        csp = app.config.get("CONTENT_SECURITY_POLICY")
        if csp:
            resp.headers["Content-Security-Policy"] = csp

        # HSTS should only be set when HTTPS is guaranteed.
        # Cloud Run is HTTPS behind the proxy, so it's fine.
        # For local HTTP dev, this header is ignored by most browsers on localhost anyway.
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return resp

    # Health check endpoint (useful on Cloud Run)
    @app.get("/healthz")
    def healthz():
        return {"ok": True}, 200

    return app


def _validate_required_config(app: Flask) -> None:
    # In dev, you can use a placeholder SECRET_KEY, but you should still set it.
    # In production, missing SECRET_KEY is a serious security issue.
    if not app.config.get("SECRET_KEY"):
        # Allow local dev convenience but make it explicit:
        # If you forget this in production, login sessions become insecure.
        app.logger.warning(
            "SECRET_KEY is not set. Set SECRET_KEY in environment for security.")
        # Provide a fallback only for local debugging.
        app.config["SECRET_KEY"] = os.urandom(32)

    if not app.config.get("ACCESS_CODE_HASH"):
        app.logger.warning(
            "ACCESS_CODE_HASH is not set. Login will fail until you set it.")
