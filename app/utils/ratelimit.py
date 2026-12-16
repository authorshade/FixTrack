import time

_ATTEMPTS = {}


def too_many(key, limit=5, window=60):
    """Bellek içi basit sınırlama: pencere içinde limit aşılırsa True döner."""
    now = time.time()
    recent = [t for t in _ATTEMPTS.get(key, []) if now - t < window]
    if len(recent) >= limit:
        _ATTEMPTS[key] = recent
        return True
    recent.append(now)
    _ATTEMPTS[key] = recent
    return False


def reset():
    _ATTEMPTS.clear()
