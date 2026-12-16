from flask import Flask, request

from app.constants import ROLE_LABELS, STATUS_LABELS, VAT_RATE
from app.extensions import csrf, db, login_manager
from config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Makrolar (import edilen şablonlar) bağlama erişemez; bu yüzden global.
    app.jinja_env.globals.update(
        STATUS_LABELS=STATUS_LABELS, ROLE_LABELS=ROLE_LABELS, VAT_RATE=VAT_RATE
    )

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app import models  # noqa: F401
    from app.blueprints import register_blueprints

    register_blueprints(app)

    from app.services.notification_service import register_hooks

    register_hooks()

    from app.utils.locking import register_write_lock

    register_write_lock(app)

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "same-origin")
        resp.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
            "frame-ancestors 'none'; form-action 'self'",
        )
        if request.endpoint != "static":
            resp.headers.setdefault("Cache-Control", "no-store")
        return resp

    with app.app_context():
        db.create_all()

    return app
