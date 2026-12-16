from datetime import date

from app.extensions import db
from app.models.mixins import TimestampMixin

CLOSED_STATUSES = frozenset(
    {"teslim_edildi", "iptal", "reddedildi", "onarilamadi"}
)


class ServiceTicket(TimestampMixin, db.Model):
    __tablename__ = "service_tickets"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("customers.id"), nullable=False, index=True
    )
    device_id = db.Column(
        db.Integer, db.ForeignKey("devices.id"), nullable=False, index=True
    )
    received_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    technician_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True, index=True
    )
    complaint = db.Column(db.Text, nullable=False)
    intake_condition = db.Column(db.Text, nullable=True)
    accessories = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(10), nullable=False, default="normal")
    status = db.Column(
        db.String(30), nullable=False, default="kabul_edildi", index=True
    )
    estimated_delivery = db.Column(db.Date, nullable=True)
    delivered_at = db.Column(db.DateTime, nullable=True)
    warranty_until = db.Column(db.Date, nullable=True)
    customer_approval = db.Column(
        db.String(20), nullable=False, default="bekliyor"
    )

    customer = db.relationship(
        "Customer", backref=db.backref("tickets", lazy="dynamic")
    )
    device = db.relationship("Device")
    receiver = db.relationship("User", foreign_keys=[received_by])
    technician = db.relationship(
        "User",
        foreign_keys=[technician_id],
        backref=db.backref("assigned_tickets", lazy="dynamic"),
    )
    diagnosis = db.relationship(
        "Diagnosis", uselist=False, backref="ticket",
        cascade="all, delete-orphan",
    )
    history = db.relationship(
        "StatusHistory",
        backref=db.backref("ticket_rel", lazy="joined"),
        order_by="StatusHistory.changed_at",
        cascade="all, delete-orphan",
    )
    notes = db.relationship(
        "TicketNote", backref="ticket_rel",
        order_by="TicketNote.created_at", cascade="all, delete-orphan",
    )
    parts = db.relationship("TicketPart", backref="ticket_rel")

    @property
    def is_overdue(self):
        if self.estimated_delivery is None:
            return False
        if self.status in CLOSED_STATUSES:
            return False
        return self.estimated_delivery < date.today()

    @property
    def status_label(self):
        from app.constants import STATUS_LABELS

        return STATUS_LABELS.get(self.status, self.status)

    def __repr__(self):
        return f"<ServiceTicket {self.code}>"
