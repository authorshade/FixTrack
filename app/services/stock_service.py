from app.extensions import db
from app.models import Part, StockMovement
from app.utils.numbers import MAX_QTY, check_qty


def _move(part, kind, qty, user, note, ticket=None):
    db.session.add(
        StockMovement(
            part_id=part.id, type=kind, qty=qty, user_id=user.id,
            ticket_id=ticket.id if ticket else None,
            note=(note or "").strip() or None,
        )
    )


def add_stock(part, qty, user, note="", ticket=None):
    check_qty(qty)
    part.stock_qty += qty
    _move(part, "giris", qty, user, note, ticket)
    db.session.commit()


def consume(part, qty, ticket, user):
    """BR4: stoktan düşer, yetersizse ValueError."""
    check_qty(qty)
    if part.stock_qty < qty:
        raise ValueError(
            "Yeterli stok yok (mevcut: %d). Durumu 'Parça Bekliyor' yapıp sipariş verebilirsiniz."
            % part.stock_qty
        )
    part.stock_qty -= qty
    _move(part, "cikis", qty, user, "Servis kaydında kullanıldı", ticket)
    db.session.commit()


def adjust(part, new_qty, user, note):
    """Sayım düzeltmesi: fark hareket olarak kaydedilir."""
    if new_qty is None or not 0 <= new_qty <= MAX_QTY:
        raise ValueError("Stok 0 ile %d arasında olmalıdır." % MAX_QTY)
    diff = new_qty - part.stock_qty
    if diff == 0:
        raise ValueError("Stok miktarı zaten bu değerde.")
    part.stock_qty = new_qty
    _move(part, "duzeltme", diff, user, note or "Sayım düzeltmesi")
    db.session.commit()


def low_stock_parts():
    return (
        Part.query.filter(Part.is_active.is_(True), Part.stock_qty <= Part.min_stock)
        .order_by(Part.name).all()
    )
