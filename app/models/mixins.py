from datetime import datetime

from app.extensions import db


def now_local():
    """Sunucunun yerel saati (tek şube kullanımı için yeterli)."""
    return datetime.now()


class TimestampMixin:
    created_at = db.Column(db.DateTime, nullable=False, default=now_local)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=now_local,
        onupdate=now_local,
    )
