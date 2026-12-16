from app.models import User
from tests.test_flow import open_ticket

PASSWORD = "Fixtrack123!"


def test_open_redirect_blocked(app):
    for target in ("//evil.com", "https://evil.com", "/\\evil.com", "javascript:alert(1)"):
        client = app.test_client()
        resp = client.post(
            "/auth/login?next=" + target, data={"username": "admin", "password": PASSWORD}
        )
        assert resp.status_code == 302
        assert "evil" not in resp.headers["Location"], target
        assert "javascript" not in resp.headers["Location"]


def test_login_is_rate_limited(app):
    client = app.test_client()
    codes = [
        client.post("/auth/login", data={"username": "admin", "password": "yanlis%d" % i}).status_code
        for i in range(12)
    ]
    assert 429 in codes
    good = client.post("/auth/login", data={"username": "admin", "password": PASSWORD})
    assert good.status_code == 429  # kilit doğru parolada da sürer


def test_sql_injection_is_inert(app, login):
    client = login("admin")
    for payload in ("' OR 1=1 --", "'; DROP TABLE users; --", "%' UNION SELECT 1 --"):
        for url in ("/tickets/?q=", "/customers/?q=", "/inventory/parts?q="):
            assert client.get(url + payload).status_code == 200
    anon = app.test_client()
    resp = anon.post("/takip/", data={"code": "' OR '1'='1", "last4": "' OR '1'='1"})
    assert "eşleşen bir kayıt bulunamadı" in resp.get_data(as_text=True)
    with app.app_context():
        assert User.query.count() == 4


def test_xss_is_escaped(app, login):
    client = login("danisma")
    payload = "<script>alert(1)</script>"
    client.post("/customers/new", data={"full_name": "Ali " + payload, "phone": "05559998877"})
    page = client.get("/customers/").get_data(as_text=True)
    assert payload not in page
    ticket = open_ticket(app, login)
    client.post("/repair/%d/notes" % ticket.id, data={"body": payload + " not metni"})
    detail = client.get("/tickets/%d" % ticket.id).get_data(as_text=True)
    assert payload not in detail and "&lt;script&gt;" in detail


def test_security_headers(app):
    resp = app.test_client().get("/auth/login")
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
    assert "HttpOnly" in app.test_client().post(
        "/auth/login", data={"username": "admin", "password": PASSWORD}
    ).headers["Set-Cookie"]


def test_weak_password_rejected(app, login):
    admin = login("admin")
    admin.post("/users/new", data={
        "username": "zayif", "full_name": "Zayıf Kişi", "role": "reception",
        "password": "123", "confirm_password": "123"})
    with app.app_context():
        assert User.query.filter_by(username="zayif").first() is None


def test_csv_formula_injection_neutralised(app, login):
    from app.blueprints.reports.routes_reports import _safe_cell
    assert _safe_cell("=HYPERLINK(\"http://x\")").startswith("'")
    assert _safe_cell("@SUM(A1)").startswith("'")
    assert _safe_cell("Normal") == "Normal" and _safe_cell(12) == 12


def test_public_lookup_per_code_limit(app, login):
    ticket = open_ticket(app, login)
    from app.utils import ratelimit
    anon = app.test_client()
    seen = set()
    for i in range(14):
        # IP sınırı devreye girmesin diye her denemeden önce IP sayacı silinir
        for key in [k for k in ratelimit._ATTEMPTS if k.startswith("takip:")]:
            del ratelimit._ATTEMPTS[key]
        resp = anon.post("/takip/", data={"code": ticket.code, "last4": "%04d" % i})
        seen.add(resp.status_code)
    assert 429 in seen


def test_debug_is_off_by_default():
    import run
    assert run.app.debug is False
