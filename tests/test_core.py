import pytest

from app.constants import TRANSITIONS
from app.extensions import db
from app.models import Part
from app.services import stock_service


def test_transitions_only_point_to_known_statuses():
    known = set(TRANSITIONS)
    for source, targets in TRANSITIONS.items():
        assert set(targets) <= known, source
    assert TRANSITIONS["teslim_edildi"] == ()


def test_stock_cannot_go_negative(app):
    with app.app_context():
        part = Part.query.first()
        with pytest.raises(ValueError):
            stock_service.consume(part, part.stock_qty + 1, None, None)


def test_wrong_password_rejected(app):
    resp = app.test_client().post("/auth/login", data={"username": "admin", "password": "yanlis"})
    assert resp.status_code == 200
    assert app.test_client().get("/reports/").status_code in (302, 401)


def test_cancel_returns_parts_to_stock(app):
    from app.models import Device, User
    from app.services import status_service, usage_service
    from app.services.ticket_service import create_ticket
    with app.app_context():
        admin = User.query.filter_by(username="admin").first()
        part = Part.query.first()
        start = part.stock_qty
        device = Device.query.first()
        ticket = create_ticket({"device_id": device.id, "complaint": "Açılmıyor, ekran gelmiyor"}, admin)
        ticket.customer_approval = "onaylandi"
        ticket.status = "onarimda"
        db.session.commit()
        usage_service.use_part(ticket, part, 2, admin)
        assert part.stock_qty == start - 2
        ticket.status = "parca_bekliyor"
        db.session.commit()
        status_service.change_status(ticket, "iptal", admin)
        assert part.stock_qty == start


@pytest.mark.parametrize("raw, expected", [
    ("0532 111 22 33", "05321112233"), ("+90 532 111 22 33", "05321112233"),
    ("0090 532 111 22 33", "05321112233"), ("(0532) 111-22-33", "05321112233"),
    ("5321112233", "05321112233"),
])
def test_phone_is_normalised(raw, expected):
    from app.utils.validators import normalize_phone
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize("raw", ["", "123", "05321112233abc", "0532 111 22 3", "00532111223", "+1 202 555 0100"])
def test_bad_phone_rejected(raw):
    from app.utils.validators import normalize_phone
    with pytest.raises(ValueError):
        normalize_phone(raw)


def test_duplicate_serial_for_same_customer_rejected(app, login):
    client = login("danisma")
    form = {"type": "telefon", "brand": "Samsung", "model": "S22", "serial_no": "sn12345"}
    resp = client.post("/devices/new/1", data=form)
    assert resp.status_code == 200 and "zaten kayıtlı" in resp.get_data(as_text=True)
    form["serial_no"] = "SN-OTHER-1"
    assert client.post("/devices/new/1", data=form).status_code == 302


def test_search_ignores_turkish_case_and_accents(app, login):
    from app.models import Customer
    with app.app_context():
        for name, phone in (("ŞÜKRÜ ÇAĞLAR", "05320000001"), ("İsmail Işık", "05320000002")):
            db.session.add(Customer(full_name=name, phone=phone))
        db.session.commit()
    client = login("danisma")
    for query, expected in (("şükrü", "ŞÜKRÜ"), ("ismail", "İsmail"), ("ISIK", "İsmail"),
                            ("caglar", "ŞÜKRÜ"), ("0532 000 0002", "İsmail")):
        assert expected in client.get("/customers/?q=" + query).get_data(as_text=True), query
    page = client.get("/customers/?q=%25").get_data(as_text=True)  # '%' joker olarak çalışmamalı
    assert "ŞÜKRÜ" not in page and "İsmail" not in page
