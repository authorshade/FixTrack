from app.extensions import db
from app.models.mixins import TimestampMixin


class Customer(TimestampMixin, db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=True, index=True)
    email = db.Column(db.String(120), nullable=True)
    address = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    devices = db.relationship(
        "Device",
        backref=db.backref("owner", lazy="joined"),
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Customer {self.full_name}>"


class Device(TimestampMixin, db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.id"),
        nullable=False,
        index=True,
    )
    type = db.Column(db.String(20), nullable=False)
    brand = db.Column(db.String(50), nullable=True)
    model = db.Column(db.String(50), nullable=True)
    serial_no = db.Column(db.String(80), nullable=True, index=True)
    color = db.Column(db.String(30), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<Device {self.brand} {self.model}>"
