from app.extensions import db
from app.models import TicketPart
from app.services import stock_service

USABLE_STATUSES = ("onarimda", "parca_bekliyor")


def _check_open(ticket):
    if ticket.invoice is not None:
        raise ValueError("Fatura kesildikten sonra parça değiştirilemez.")


def use_part(ticket, part, qty, user):
    """BR3: müşteri onayı olmadan parça kullanılamaz."""
    _check_open(ticket)
    if ticket.customer_approval != "onaylandi":
        raise ValueError("Müşteri onayı olmadan parça kullanılamaz.")
    if ticket.status not in USABLE_STATUSES:
        raise ValueError("Parça yalnızca onarım aşamasında eklenebilir.")
    if not part.is_active:
        raise ValueError("Bu parça pasif durumda.")
    stock_service.consume(part, qty, ticket, user)
    line = next((p for p in ticket.parts if p.part_id == part.id), None)
    if line:
        line.qty += qty
    else:
        db.session.add(
            TicketPart(ticket_id=ticket.id, part_id=part.id, qty=qty,
                       unit_price=part.sale_price)
        )
    db.session.commit()


def return_part(ticket, line, user):
    """Kullanılan parçayı geri alır, stoğa iade eder."""
    _check_open(ticket)
    if line.ticket_id != ticket.id:
        raise ValueError("Parça bu kayda ait değil.")
    stock_service.add_stock(line.part, line.qty, user, "Servis kaydından iade", ticket)
    db.session.delete(line)
    db.session.commit()


def release_parts(ticket, user):
    """Kayıt iptal edilince kullanılan tüm parçaları stoğa iade eder."""
    for line in list(ticket.parts):
        stock_service.add_stock(line.part, line.qty, user, "Kayıt iptali: iade", ticket)
        db.session.delete(line)
    db.session.commit()
