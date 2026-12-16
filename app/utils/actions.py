from flask import flash

from app.extensions import db


def attempt(action, success):
    """Servis çağrısını çalıştırır; ValueError'u flash eder. Başarıda True döner."""
    try:
        action()
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "error")
        return False
    flash(success, "success")
    return True
