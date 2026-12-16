from app import create_app
from app.extensions import db
from app.models import Customer, Device, User
from config import TestConfig


def test_user_and_device_relationships():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()

        user = User(username="admin", full_name="Admin")
        user.set_password("Fixtrack123!")
        db.session.add(user)

        customer = Customer(full_name="Ali Vural", phone="5321112233")
        device = Device(
            owner=customer, type="telefon", brand="Samsung",
            model="Galaxy S22", serial_no="SM-S901",
        )
        db.session.add_all([customer, device])
        db.session.commit()

        assert user.check_password("Fixtrack123!")
        assert device.owner.id == customer.id
        assert customer.devices.count() == 1
        assert device.customer_id == customer.id
