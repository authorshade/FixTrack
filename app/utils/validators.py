import re

_NAME_RE = re.compile(r"^[A-Za-zÇĞİÖŞÜçğıöşü .'-]+$")


def normalize_phone(s):
    """Telefonu 0 ile başlayan 11 haneye çevirir (+90 / 0090 / 90 öneki atılır)."""
    raw = (s or "").strip()
    if re.search(r"[^\d\s+\-().]", raw):
        raise ValueError("Telefon numarası yalnızca rakam ve + - ( ) karakterleri içerebilir.")
    digits = "".join(ch for ch in raw if ch.isdigit())
    if digits.startswith("0090") and len(digits) == 14:
        digits = digits[4:]
    elif digits.startswith("90") and len(digits) == 12:
        digits = digits[2:]
    if len(digits) == 10 and not digits.startswith("0"):
        digits = "0" + digits
    if len(digits) != 11 or not digits.startswith("0") or digits[1] == "0":
        raise ValueError("Telefon numarası 10 veya 11 haneli olmalıdır (örn. 0532 111 22 33).")
    return digits


def validate_name(s):
    """Ad en az 3 karakter, yalnızca harf/boşluk/'.-' içerebilir."""
    s = (s or "").strip()
    if len(s) < 3:
        raise ValueError("Ad soyad en az 3 karakter olmalıdır.")
    if not _NAME_RE.match(s):
        raise ValueError("Ad soyad yalnızca harf, boşluk ve '.-' içerebilir.")
    return s
