import pytest

from app import create_app
from app.extensions import db
from app.models import Customer, Device, Part, Supplier, User
from app.utils import ratelimit
from config import TestConfig

PASSWORD = "Fixtrack123!"


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
        for username, role in (
            ("admin", "admin"), ("danisma", "reception"),
            ("teknisyen", "technician"), ("depo", "warehouse"),
        ):
            user = User(username=username, full_name=username.title(), role=role)
            user.set_password(PASSWORD)
            db.session.add(user)
        customer = Customer(full_name="Ali Vural", phone="05321112233", email="ali@example.com")
        db.session.add(customer)
        db.session.flush()
        db.session.add(Device(customer_id=customer.id, type="telefon", brand="Samsung",
                              model="S22", serial_no="SN12345"))
        supplier = Supplier(name="Parça A.Ş.")
        db.session.add(supplier)
        db.session.flush()
        db.session.add(Part(sku="EKR-1", name="Ekran", unit_cost=100, sale_price=200,
                            stock_qty=5, min_stock=2, supplier_id=supplier.id))
        db.session.commit()
        ratelimit.reset()
    yield app


@pytest.fixture()
def login(app):
    def _login(username):
        client = app.test_client()
        client.post("/auth/login", data={"username": username, "password": PASSWORD})
        return client
    return _login
