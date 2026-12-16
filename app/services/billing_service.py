from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from app.constants import PAYMENT_METHODS, VAT_RATE, WARRANTY_DAYS
from app.extensions import db
from app.models import Invoice, Payment
from app.services import status_service
from app.utils.codes import next_code
from app.utils.numbers import parse_money

INVOICE_STATUSES = ("hazir", "reddedildi", "onarilamadi")
CENT = Decimal("0.01")


def _q(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def calc_totals(ticket):
    """BR6: toplam = işçilik + parça, KDV %20."""
    labor = _q(ticket.diagnosis.labor_cost) if ticket.diagnosis else _q(0)
    parts = _q(sum((line.line_total for line in ticket.parts), Decimal(0)))
    subtotal = labor + parts
    vat = _q(subtotal * Decimal(str(VAT_RATE)))
    return {
        "labor_total": labor, "parts_total": parts, "subtotal": subtotal,
        "vat_amount": vat, "grand_total": subtotal + vat,
    }


def create_invoice(ticket, user):
    if ticket.status not in INVOICE_STATUSES:
        raise ValueError("Fatura yalnızca hazır, reddedilen veya onarılamayan kayıtlar için kesilir.")
    if ticket.invoice is not None:
        raise ValueError("Bu kayıt için fatura zaten kesilmiş.")
    totals = calc_totals(ticket)
    invoice = Invoice(
        invoice_no=next_code("FTR", Invoice, "invoice_no"), ticket_id=ticket.id,
        status="odendi" if totals["grand_total"] == 0 else "odenmedi", **totals,
    )
    db.session.add(invoice)
    db.session.commit()
    return invoice


def add_payment(invoice, amount, method, user):
    amount = parse_money(amount, "Tutar", allow_zero=False)
    if method not in PAYMENT_METHODS:
        raise ValueError("Geçersiz ödeme yöntemi.")
    if amount > invoice.balance:
        raise ValueError("Tutar kalan bakiyeyi aşamaz (kalan: %s TL)." % invoice.balance)
    db.session.add(
        Payment(invoice_id=invoice.id, amount=amount, method=method, user_id=user.id)
    )
    db.session.flush()
    db.session.refresh(invoice)
    invoice.status = "odendi" if invoice.balance == 0 else "kismi"
    db.session.commit()


def deliver_ticket(ticket, user):
    """BR7: ödenmemiş faturayla teslim yok; onarılan cihaza 90 gün garanti."""
    invoice = ticket.invoice
    if invoice is None or invoice.status != "odendi":
        raise ValueError("Teslim için fatura kesilmeli ve tamamen ödenmelidir.")
    ticket.delivered_at = datetime.now()
    if ticket.status == "hazir":
        ticket.warranty_until = date.today() + timedelta(days=WARRANTY_DAYS)
    status_service.change_status(ticket, "teslim_edildi", user, "Cihaz teslim edildi.")
