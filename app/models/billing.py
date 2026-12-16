from app.extensions import db
from app.models.mixins import TimestampMixin, now_local


class Invoice(TimestampMixin, db.Model):
    __tablename__ = "invoices"

    id = db.Column(db.Integer, primary_key=True)
    invoice_no = db.Column(
        db.String(20), unique=True, nullable=False, index=True
    )
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"),
        nullable=False, unique=True,
    )
    labor_total = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    parts_total = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    vat_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    grand_total = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    status = db.Column(
        db.String(10), nullable=False, default="odenmedi", index=True
    )  # odenmedi|kismi|odendi
    issued_at = db.Column(
        db.DateTime, nullable=False, default=now_local, index=True
    )

    ticket_rel = db.relationship(
        "ServiceTicket", backref=db.backref("invoice", uselist=False)
    )
    payments = db.relationship(
        "Payment", backref="invoice_rel", order_by="Payment.paid_at"
    )

    @property
    def paid_total(self):
        return sum(p.amount or 0 for p in self.payments)

    @property
    def balance(self):
        return (self.grand_total or 0) - self.paid_total

    def __repr__(self):
        return f"<Invoice {self.invoice_no}>"


class Payment(TimestampMixin, db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(
        db.Integer, db.ForeignKey("invoices.id"), nullable=False, index=True
    )
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(10), nullable=False)  # nakit|kart|havale
    paid_at = db.Column(
        db.DateTime, nullable=False, default=now_local, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )

    user = db.relationship("User", foreign_keys=[user_id])

    def __repr__(self):
        return f"<Payment {self.amount} {self.method}>"
