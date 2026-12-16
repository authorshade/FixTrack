from datetime import date, timedelta

from app.extensions import db
from app.models import Device, Invoice, Part, ServiceTicket, User


def fetch(app, model, **filters):
    with app.app_context():
        obj = model.query.filter_by(**filters).first()
        db.session.expunge_all()
        return obj


def refetch(app, ticket_id):
    with app.app_context():
        return db.session.get(ServiceTicket, ticket_id)


def open_ticket(app, login):
    device = fetch(app, Device)
    resp = login("danisma").post(
        "/tickets/new?customer_id=%d" % device.customer_id,
        data={"device_id": device.id, "complaint": "Ekran kırık ve dokunmatik çalışmıyor",
              "priority": "normal",
              "estimated_delivery": (date.today() + timedelta(days=3)).isoformat()},
    )
    assert resp.status_code == 302
    return fetch(app, ServiceTicket)


def to_repair(app, login, ticket):
    tech = fetch(app, User, username="teknisyen")
    login("danisma").post("/repair/%d/assign" % ticket.id, data={"technician_id": tech.id})
    login("teknisyen").post(
        "/repair/%d/diagnosis" % ticket.id,
        data={"findings": "Ekran değişmeli", "fault_category": "ekran",
              "labor_cost": "100", "repairable": "1"},
    )
    login("danisma").post("/repair/%d/approval" % ticket.id, data={"decision": "onay"})


def test_full_flow(app, login):
    ticket = open_ticket(app, login)
    assert ticket.code.startswith("SRV-") and ticket.status == "kabul_edildi"
    to_repair(app, login, ticket)
    ticket = refetch(app, ticket.id)
    assert ticket.status == "onarimda" and ticket.customer_approval == "onaylandi"

    tech = login("teknisyen")
    part = fetch(app, Part)
    tech.post("/inventory/ticket/%d/parts" % ticket.id, data={"part_id": part.id, "qty": 2})
    assert fetch(app, Part).stock_qty == 3
    tech.post("/repair/%d/status" % ticket.id, data={"to_status": "test_ediliyor"})
    tech.post("/repair/%d/status" % ticket.id, data={"to_status": "hazir"})

    reception = login("danisma")
    reception.post("/billing/ticket/%d/invoice" % ticket.id)
    invoice = fetch(app, Invoice)
    assert float(invoice.grand_total) == 600.0  # (100 + 400) * 1.20
    reception.post("/billing/ticket/%d/deliver" % ticket.id)
    assert refetch(app, ticket.id).status == "hazir"  # ödenmeden teslim yok
    reception.post("/billing/invoice/%d/payment" % invoice.id,
                   data={"amount": "600", "method": "nakit"})
    reception.post("/billing/ticket/%d/deliver" % ticket.id)
    done = refetch(app, ticket.id)
    assert done.status == "teslim_edildi" and done.warranty_until is not None


def test_public_lookup_needs_phone_digits(app, login):
    ticket = open_ticket(app, login)
    client = app.test_client()
    bad = client.post("/takip/", data={"code": ticket.code, "last4": "0000"})
    assert "eşleşen bir kayıt bulunamadı" in bad.get_data(as_text=True)
    good = client.post("/takip/", data={"code": ticket.code, "last4": "2233"})
    page = good.get_data(as_text=True)
    assert ticket.code in page and "Ali Vural" not in page


def test_parts_need_customer_approval(app, login):
    ticket = open_ticket(app, login)
    with app.app_context():
        row = db.session.get(ServiceTicket, ticket.id)
        row.technician_id = User.query.filter_by(username="teknisyen").first().id
        row.status = "onarimda"
        db.session.commit()
    part = fetch(app, Part)
    login("teknisyen").post("/inventory/ticket/%d/parts" % ticket.id,
                            data={"part_id": part.id, "qty": 1})
    assert fetch(app, Part).stock_qty == 5


def test_roles_are_enforced(app, login):
    assert login("depo").get("/users/").status_code == 403
    assert login("teknisyen").get("/billing/").status_code == 403
    assert login("danisma").get("/reports/").status_code == 403
    assert login("admin").get("/reports/").status_code == 200
