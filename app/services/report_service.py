from datetime import date, datetime, time

from app.constants import STATUS_LABELS, STATUSES
from app.extensions import db
from app.models import Part, PartOrder, Payment, ServiceTicket
from app.models.ticket import CLOSED_STATUSES

MONTHS = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")


def _tickets_for(user):
    query = ServiceTicket.query
    if user.role == "technician":
        query = query.filter(ServiceTicket.technician_id == user.id)
    return query


def _today_income():
    start = datetime.combine(date.today(), time.min)
    total = db.session.query(db.func.sum(Payment.amount)).filter(Payment.paid_at >= start).scalar()
    return total or 0


def kpis(user):
    """Role göre gösterilecek özet sayılar. Uygun olmayanlar None döner."""
    base = _tickets_for(user)
    open_q = base.filter(ServiceTicket.status.notin_(CLOSED_STATUSES))
    overdue = open_q.filter(ServiceTicket.estimated_delivery < date.today()).count()
    show_stock = user.role in ("admin", "warehouse", "technician")
    return {
        "open": open_q.count(),
        "ready": base.filter(ServiceTicket.status == "hazir").count(),
        "overdue": overdue,
        "low_stock": Part.query.filter(
            Part.is_active.is_(True), Part.stock_qty <= Part.min_stock
        ).count() if show_stock else None,
        "pending_orders": PartOrder.query.filter_by(status="siparis_verildi").count()
        if user.role in ("admin", "warehouse") else None,
        "today_income": _today_income() if user.role in ("admin", "reception") else None,
    }


def status_distribution(user):
    rows = (
        _tickets_for(user)
        .with_entities(ServiceTicket.status, db.func.count(ServiceTicket.id))
        .group_by(ServiceTicket.status).all()
    )
    counts = dict(rows)
    labels = [STATUS_LABELS[s] for s in STATUSES if counts.get(s)]
    values = [counts[s] for s in STATUSES if counts.get(s)]
    return {"labels": labels, "values": values}


def monthly_revenue(months=6):
    today = date.today()
    keys = []
    year, month = today.year, today.month
    for _ in range(months):
        keys.append((year, month))
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    keys.reverse()
    totals = dict.fromkeys(keys, 0.0)
    for payment in Payment.query.all():
        key = (payment.paid_at.year, payment.paid_at.month)
        if key in totals:
            totals[key] += float(payment.amount)
    return {
        "labels": ["%s %d" % (MONTHS[m - 1], y) for y, m in keys],
        "values": [round(totals[k], 2) for k in keys],
    }
