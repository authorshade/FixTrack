"""Yazma isteklerini sıraya sokar: stok, ödeme ve teslim gibi kontrol-sonra-yaz işlemleri yarışmasın."""
import threading

from flask import g, request

_WRITE_LOCK = threading.RLock()


def register_write_lock(app):
    @app.before_request
    def _acquire():
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            _WRITE_LOCK.acquire()
            g.write_lock_held = True

    @app.teardown_request
    def _release(_exc):
        if g.pop("write_lock_held", False):
            _WRITE_LOCK.release()
