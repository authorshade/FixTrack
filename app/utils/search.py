"""Türkçe karakterlere duyarsız arama (SQLite'ın LIKE'ı yalnızca ASCII büyük/küçük harfi bilir)."""
from sqlalchemy import event, func, or_
from sqlalchemy.engine import Engine

_TABLE = str.maketrans("İIıÇçĞğÖöŞşÜü", "iiiccggoossuu")


def fold(text):
    """Küçük harfe ve aksansız biçime çevirir: 'ŞÜKRÜ' -> 'sukru', 'İsmail' -> 'ismail'."""
    return (text or "").translate(_TABLE).lower()


@event.listens_for(Engine, "connect")
def _register_fold(dbapi_connection, _record):
    if dbapi_connection.__class__.__module__.startswith("sqlite3"):
        dbapi_connection.create_function("tr_fold", 1, fold, deterministic=True)


def search_filter(query_text, text_columns, phone_columns=()):
    """Aranan metni sütunlarda arar; telefon sütunlarında yalnızca rakamlarla eşleştirir."""
    escaped = fold(query_text.strip()).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    clauses = [func.tr_fold(col).like("%" + escaped + "%", escape="\\") for col in text_columns]
    digits = "".join(ch for ch in query_text if ch.isdigit())
    clauses += [col.like("%" + digits + "%") for col in phone_columns if digits]
    return or_(*clauses)
