from app.extensions import db
from app.models.mixins import TimestampMixin, now_local


class Diagnosis(TimestampMixin, db.Model):
    __tablename__ = "diagnoses"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"),
        nullable=False, unique=True,
    )
    technician_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    findings = db.Column(db.Text, nullable=False)
    fault_category = db.Column(db.String(50), nullable=True)
    labor_cost = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    repairable = db.Column(db.Boolean, nullable=False, default=True)

    technician = db.relationship("User", foreign_keys=[technician_id])

    def __repr__(self):
        return f"<Diagnosis ticket={self.ticket_id}>"


class StatusHistory(TimestampMixin, db.Model):
    __tablename__ = "ticket_status_history"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"),
        nullable=False, index=True,
    )
    from_status = db.Column(db.String(30), nullable=True)
    to_status = db.Column(db.String(30), nullable=False)
    changed_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    note = db.Column(db.Text, nullable=True)
    changed_at = db.Column(
        db.DateTime, nullable=False, default=now_local, index=True
    )

    user = db.relationship("User", foreign_keys=[changed_by])

    def __repr__(self):
        return f"<StatusHistory {self.from_status}->{self.to_status}>"


class TicketNote(TimestampMixin, db.Model):
    __tablename__ = "ticket_notes"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("service_tickets.id"),
        nullable=False, index=True,
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    body = db.Column(db.Text, nullable=False)

    user = db.relationship("User", foreign_keys=[user_id])

    def __repr__(self):
        return f"<TicketNote {self.id}>"
