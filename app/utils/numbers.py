"""Kullanıcıdan gelen sayıların güvenli okunması (taşma, NaN, sonsuz değerler)."""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from flask import request
from wtforms.validators import StopValidation

MAX_ID = 2_147_483_647
MAX_QTY = 1_000_000
MAX_MONEY = Decimal("10000000")
_CENT = Decimal("0.01")


def int_arg(source, name):
    """Form/sorgu değerini 0..MAX_ID aralığında int olarak okur; olmazsa None."""
    try:
        value = int(source.get(name, ""))
    except (TypeError, ValueError):
        return None
    return value if 0 <= value <= MAX_ID else None


def page_arg():
    return min(int_arg(request.args, "page") or 1, 100_000)


def parse_money(value, label, allow_zero=True):
    """Virgüllü/noktalı tutarı 2 haneli Decimal'e çevirir; geçersiz/sonsuz/aşırı ise ValueError."""
    try:
        amount = Decimal(str(value).strip().replace(",", ".")).quantize(_CENT, ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise ValueError("%s sayı olmalıdır." % label) from None
    if not amount.is_finite():
        raise ValueError("%s sayı olmalıdır." % label)
    if amount < 0 or (amount == 0 and not allow_zero):
        rule = "negatif olmayan bir sayı" if allow_zero else "sıfırdan büyük"
        raise ValueError("%s %s olmalıdır." % (label, rule))
    if amount > MAX_MONEY:
        raise ValueError("%s en fazla %s olabilir." % (label, MAX_MONEY))
    return amount


def check_qty(qty):
    if qty is None or qty <= 0:
        raise ValueError("Adet sıfırdan büyük olmalıdır.")
    if qty > MAX_QTY:
        raise ValueError("Adet en fazla %d olabilir." % MAX_QTY)


def finite_money(form, field):
    """WTForms doğrulayıcısı: NaN/sonsuz ve aşırı büyük tutarları reddeder."""
    value = field.data
    if value is None:
        return
    if not value.is_finite() or value < 0 or value > MAX_MONEY:
        raise StopValidation("Tutar 0 ile %s arasında olmalıdır." % MAX_MONEY)
