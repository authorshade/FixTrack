import re

from app.extensions import db
from app.models import ServiceTicket, User
from tests.test_flow import open_ticket

PASSWORD = "Fixtrack123!"


def all_get_urls(app):
    urls = []
    for rule in app.url_map.iter_rules():
        if "GET" in rule.methods and rule.endpoint != "static":
            urls.append(re.sub(r"<[^>]+>", "1", rule.rule))
    return urls


def test_every_page_requires_login(app):
    public = ("/auth/login", "/takip/")
    anon = app.test_client()
    for url in all_get_urls(app):
        if url in public:
            continue
        resp = anon.get(url)
        assert resp.status_code in (301, 302, 308, 404), (url, resp.status_code)
        if resp.status_code == 302:
            assert "/auth/login" in resp.headers["Location"], url


def test_every_post_requires_login(app):
    anon = app.test_client()
    for rule in app.url_map.iter_rules():
        if "POST" in rule.methods and rule.endpoint != "static":
            url = re.sub(r"<[^>]+>", "1", rule.rule)
            if url in ("/auth/login", "/takip/"):
                continue
            resp = anon.post(url, data={})
            assert resp.status_code in (302, 401, 403, 404), (url, resp.status_code)


def test_csrf_blocks_forged_post(app, login):
    client = login("danisma")
    app.config["WTF_CSRF_ENABLED"] = True
    resp = client.post("/customers/new", data={"full_name": "Sahte", "phone": "05550000000"})
    assert resp.status_code == 400
    assert client.post("/auth/logout").status_code == 400
    assert client.get("/auth/logout").status_code == 405


def test_technician_cannot_touch_other_tickets(app, login):
    ticket = open_ticket(app, login)  # teknisyene atanmadı
    tech = login("teknisyen")
    assert tech.get("/tickets/%d" % ticket.id).status_code == 403
    assert tech.get("/tickets/%d/receipt" % ticket.id).status_code == 403
    for path, data in (
        ("/repair/%d/notes" % ticket.id, {"body": "deneme notu"}),
        ("/repair/%d/status" % ticket.id, {"to_status": "iptal"}),
        ("/repair/%d/diagnosis" % ticket.id, {"findings": "x" * 12}),
        ("/inventory/ticket/%d/parts" % ticket.id, {"part_id": 1, "qty": 1}),
    ):
        assert tech.post(path, data=data).status_code == 403, path
    with app.app_context():
        assert db.session.get(ServiceTicket, ticket.id).status == "kabul_edildi"


def test_role_matrix_blocks_privilege_escalation(app, login):
    reception = login("danisma")
    assert reception.post("/users/new", data={
        "username": "hack", "full_name": "Hack Er", "role": "admin",
        "password": "Sifre12345", "confirm_password": "Sifre12345"}).status_code == 403
    assert reception.post("/users/1/toggle").status_code == 403
    warehouse = login("depo")
    assert warehouse.post("/billing/ticket/1/invoice").status_code == 403
    assert warehouse.get("/tickets/").status_code == 403
    with app.app_context():
        assert User.query.filter_by(username="hack").first() is None


def test_disabled_user_loses_session(app, login):
    tech = login("teknisyen")
    assert tech.get("/tickets/board").status_code == 200
    with app.app_context():
        User.query.filter_by(username="teknisyen").first().is_active = False
        db.session.commit()
    assert tech.get("/tickets/board").status_code == 302


def test_admin_cannot_demote_self(app, login):
    admin = login("admin")
    with app.app_context():
        uid = User.query.filter_by(username="admin").first().id
    admin.post("/users/%d/edit" % uid, data={
        "username": "admin", "full_name": "Admin Kişi", "role": "reception"})
    with app.app_context():
        assert db.session.get(User, uid).role == "admin"
