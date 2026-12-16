from app.extensions import db
from app.models.mixins import TimestampMixin, now_local


class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"),
        nullable=False, index=True,
    )
    customer_id = db.Column(
        db.Integer, db.ForeignKey("customers.id"), nullable=False, index=True
    )
    channel = db.Column(db.String(10), nullable=False)  # sms|email
    template_key = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.String(10), nullable=False, default="gonderildi"
    )  # gonderildi|hata
    sent_at = db.Column(
        db.DateTime, nullable=False, default=now_local, index=True
    )

    ticket_rel = db.relationship("ServiceTicket", backref="notifications")
    customer = db.relationship("Customer", backref="notifications")

    def __repr__(self):
        return f"<Notification {self.channel} {self.template_key}>"
