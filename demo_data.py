"""Örnek (demo) veriler: inceleme için her tablodan yaklaşık 10 kayıt."""
from datetime import date, datetime, timedelta

from app.extensions import db
from app.models import Customer, Device, Part, Supplier, User
from app.services import (
    billing_service,
    order_service,
    repair_service,
    status_service,
    ticket_service,
    usage_service,
)
from demo_rows import COMPLAINTS, CUSTOMERS, DEVICES, PARTS, SUPPLIERS


def _user(username):
    return User.query.filter_by(username=username).first()


def _backdate(ticket, days):
    stamp = datetime.now() - timedelta(days=days)
    ticket.created_at = stamp
    if ticket.invoice:
        ticket.invoice.issued_at = stamp + timedelta(days=2)
        for pay in ticket.invoice.payments:
            pay.paid_at = stamp + timedelta(days=3)
    if ticket.delivered_at:
        ticket.delivered_at = stamp + timedelta(days=3)
        ticket.warranty_until = ticket.delivered_at.date() + timedelta(days=90)
    db.session.commit()


def _progress(ticket, step, parts, users):
    """Kaydı istenen aşamaya kadar gerçek servis fonksiyonlarıyla ilerletir."""
    reception, tech = users
    if step >= 1:
        status_service.assign_technician(ticket, tech, reception)
    if step >= 2:
        repair_service.save_diagnosis(ticket, tech, {
            "findings": "Cihaz incelendi, arıza tespit edildi.", "fault_category": "donanım",
            "labor_cost": "150", "repairable": "1"})
    if step >= 3:
        repair_service.set_approval(ticket, reception, "onay")
        usage_service.use_part(ticket, parts[ticket.id % len(parts)], 1, tech)
    if step >= 4:
        status_service.change_status(ticket, "test_ediliyor", tech)
    if step >= 5:
        status_service.change_status(ticket, "hazir", tech)


def add_demo():
    admin, reception, tech, store = (_user(n) for n in ("admin", "danisma", "teknisyen", "depo"))
    customers = [Customer(full_name=n, phone=p, address=a) for n, p, a in CUSTOMERS]
    suppliers = [Supplier(name=n, phone="0224555%04d" % (1000 + i)) for i, n in enumerate(SUPPLIERS)]
    db.session.add_all(customers + suppliers)
    db.session.flush()
    for (kind, brand, model, serial), cust in zip(DEVICES, customers, strict=True):
        db.session.add(Device(customer_id=cust.id, type=kind, brand=brand, model=model, serial_no=serial))
    parts = [Part(sku=s, name=n, category=c, unit_cost=a, sale_price=b, stock_qty=q, min_stock=m,
                  supplier=suppliers[i]) for i, (s, n, c, a, b, q, m) in enumerate(PARTS)]
    db.session.add_all(parts)
    db.session.commit()
    _tickets(reception, tech, parts)
    _orders(store, suppliers, parts)


def _settle(ticket, how, reception):
    """Faturayı keser; how: None | 'kısmi' | ödeme yöntemi (ödeyip teslim eder)."""
    invoice = billing_service.create_invoice(ticket, reception)
    if how == "kısmi":
        billing_service.add_payment(invoice, invoice.grand_total / 2, "nakit", reception)
    elif how:
        billing_service.add_payment(invoice, invoice.grand_total, how, reception)
        if ticket.status == "hazir":
            billing_service.deliver_ticket(ticket, reception)


def _tickets(reception, tech, parts):
    # (adım, sonuç, kaç gün önce, öncelik)  adım: 0 kabul ... 5 hazır
    plan = [(5, "havale", 150, "normal"), (5, "kart", 70, "normal"), (2, "nakit", 40, "normal"),
            (5, "kısmi", 12, "normal"), (4, None, 8, "normal"), (3, None, 6, "acil"), (3, None, 5, "normal"),
            (2, None, 3, "acil"), (1, None, 2, "normal"), (0, None, 1, "normal")]
    for i, (step, outcome, days, priority) in enumerate(plan):
        ticket = ticket_service.create_ticket({
            "device_id": i + 1, "complaint": COMPLAINTS[i], "priority": priority,
            "estimated_delivery": date.today() + timedelta(days=5)}, reception)
        _progress(ticket, step, parts, (reception, tech))
        if i == 2:
            repair_service.set_approval(ticket, reception, "red")
        if i == 6:
            status_service.change_status(ticket, "parca_bekliyor", tech, "Parça siparişi bekleniyor.")
            repair_service.add_note(ticket, tech, "Müşteriye parça süresi telefonla bildirildi.")
        if outcome:
            _settle(ticket, outcome, reception)
        _backdate(ticket, days)


def _orders(store, suppliers, parts):
    for i in range(10):
        order = order_service.create_order(suppliers[9 - i], parts[9 - i], 5 + i, store)
        if i < 6:
            order_service.receive_order(order, store)
        elif i < 8:
            order_service.cancel_order(order)
        order.ordered_at = datetime.now() - timedelta(days=30 - i * 3)
        db.session.commit()
