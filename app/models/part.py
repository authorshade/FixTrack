from app.extensions import db
from app.models.mixins import TimestampMixin


class Supplier(TimestampMixin, db.Model):
    __tablename__ = "suppliers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    address = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    def __repr__(self):
        return f"<Supplier {self.name}>"


class Part(TimestampMixin, db.Model):
    __tablename__ = "parts"

    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(40), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), nullable=True)
    unit_cost = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    sale_price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    stock_qty = db.Column(db.Integer, nullable=False, default=0)
    min_stock = db.Column(db.Integer, nullable=False, default=0)
    supplier_id = db.Column(
        db.Integer, db.ForeignKey("suppliers.id"), nullable=True, index=True
    )
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    supplier = db.relationship(
        "Supplier", backref=db.backref("parts", lazy="dynamic")
    )
    movements = db.relationship(
        "StockMovement", backref="part_rel", order_by="StockMovement.id"
    )

    @property
    def is_low(self):
        return self.stock_qty <= self.min_stock

    def __repr__(self):
        return f"<Part {self.sku}>"


class StockMovement(TimestampMixin, db.Model):
    __tablename__ = "stock_movements"

    id = db.Column(db.Integer, primary_key=True)
    part_id = db.Column(
        db.Integer, db.ForeignKey("parts.id"), nullable=False, index=True
    )
    type = db.Column(db.String(10), nullable=False)  # giris|cikis|duzeltme
    qty = db.Column(db.Integer, nullable=False)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"), nullable=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    note = db.Column(db.Text, nullable=True)

    user = db.relationship("User", foreign_keys=[user_id])
    ticket_rel = db.relationship("ServiceTicket", foreign_keys=[ticket_id])

    def __repr__(self):
        return f"<StockMovement {self.type} {self.qty}>"


class TicketPart(TimestampMixin, db.Model):
    __tablename__ = "ticket_parts"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"),
        nullable=False, index=True,
    )
    part_id = db.Column(
        db.Integer, db.ForeignKey("parts.id"), nullable=False, index=True
    )
    qty = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    part = db.relationship("Part", backref="ticket_parts")

    @property
    def line_total(self):
        return (self.qty or 0) * (self.unit_price or 0)

    def __repr__(self):
        return f"<TicketPart ticket={self.ticket_id} part={self.part_id}>"
