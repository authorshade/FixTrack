from datetime import date

from app.extensions import db
from app.models import Device, Invoice, ServiceTicket, User
from app.models.ticket import CLOSED_STATUSES


def technician_performance():
    """Teknisyen başına atanan, teslim edilen ve açık iş sayısı."""
    rows = []
    for tech in User.query.filter_by(role="technician").order_by(User.full_name):
        tickets = ServiceTicket.query.filter_by(technician_id=tech.id)
        rows.append({
            "name": tech.full_name,
            "total": tickets.count(),
            "delivered": tickets.filter_by(status="teslim_edildi").count(),
            "open": tickets.filter(ServiceTicket.status.notin_(CLOSED_STATUSES)).count(),
        })
    return rows


def top_brands(limit=5):
    return (
        db.session.query(Device.brand, db.func.count(ServiceTicket.id))
        .join(ServiceTicket, ServiceTicket.device_id == Device.id)
        .filter(Device.brand.isnot(None))
        .group_by(Device.brand)
        .order_by(db.func.count(ServiceTicket.id).desc())
        .limit(limit).all()
    )


def overdue_tickets():
    return (
        ServiceTicket.query
        .filter(ServiceTicket.status.notin_(CLOSED_STATUSES))
        .filter(ServiceTicket.estimated_delivery < date.today())
        .order_by(ServiceTicket.estimated_delivery).all()
    )


def ticket_rows():
    head = ["Kod", "Müşteri", "Cihaz", "Durum", "Teknisyen", "Açılış", "Tahmini Teslim"]
    rows = []
    for t in ServiceTicket.query.order_by(ServiceTicket.id):
        rows.append([
            t.code, t.customer.full_name,
            ("%s %s" % (t.device.brand or "", t.device.model or "")).strip(),
            t.status_label, t.technician.full_name if t.technician else "",
            t.created_at.strftime("%d.%m.%Y"),
            t.estimated_delivery.strftime("%d.%m.%Y") if t.estimated_delivery else "",
        ])
    return head, rows


def invoice_rows():
    head = ["Fatura No", "Kayıt", "Müşteri", "İşçilik", "Parça", "KDV", "Toplam", "Durum", "Tarih"]
    rows = []
    for inv in Invoice.query.order_by(Invoice.id):
        rows.append([
            inv.invoice_no, inv.ticket_rel.code, inv.ticket_rel.customer.full_name,
            inv.labor_total, inv.parts_total, inv.vat_amount, inv.grand_total,
            inv.status, inv.issued_at.strftime("%d.%m.%Y"),
        ])
    return head, rows
