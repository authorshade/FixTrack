from app.extensions import db
from app.models.mixins import TimestampMixin, now_local


class PartOrder(TimestampMixin, db.Model):
    __tablename__ = "part_orders"

    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(
        db.Integer, db.ForeignKey("suppliers.id"), nullable=False, index=True
    )
    part_id = db.Column(
        db.Integer, db.ForeignKey("parts.id"), nullable=False, index=True
    )
    qty = db.Column(db.Integer, nullable=False)
    status = db.Column(
        db.String(20), nullable=False, default="siparis_verildi", index=True
    )  # siparis_verildi|teslim_alindi|iptal
    ordered_at = db.Column(
        db.DateTime, nullable=False, default=now_local, index=True
    )
    received_at = db.Column(db.DateTime, nullable=True)

    supplier = db.relationship("Supplier", backref="orders")
    part = db.relationship("Part", backref="orders")

    def __repr__(self):
        return f"<PartOrder {self.id} {self.status}>"
