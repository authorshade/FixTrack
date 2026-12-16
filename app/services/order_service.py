from datetime import datetime

from app.extensions import db
from app.models import PartOrder
from app.services import stock_service


def create_order(supplier, part, qty, user):
    if supplier is None or not supplier.is_active:
        raise ValueError("Geçerli bir tedarikçi seçin.")
    if part is None:
        raise ValueError("Parça seçin.")
    if qty is None or qty <= 0:
        raise ValueError("Adet sıfırdan büyük olmalıdır.")
    order = PartOrder(supplier_id=supplier.id, part_id=part.id, qty=qty)
    db.session.add(order)
    db.session.commit()
    return order


def receive_order(order, user):
    """Teslim alınan siparişi stoğa girer."""
    if order.status != "siparis_verildi":
        raise ValueError("Bu sipariş zaten kapatılmış.")
    order.status = "teslim_alindi"
    order.received_at = datetime.now()
    stock_service.add_stock(order.part, order.qty, user, "Sipariş #%d teslim alındı" % order.id)


def cancel_order(order):
    if order.status != "siparis_verildi":
        raise ValueError("Yalnızca bekleyen sipariş iptal edilebilir.")
    order.status = "iptal"
    db.session.commit()
