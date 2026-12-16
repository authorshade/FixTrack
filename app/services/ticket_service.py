from app.constants import PRIORITIES
from app.extensions import db
from app.models import Device, ServiceTicket, StatusHistory
from app.models.ticket import CLOSED_STATUSES
from app.services import status_service
from app.utils.codes import next_code


def open_ticket_for_serial(serial_no):
    """BR10: aynı seri no ile açık servis kaydı varsa onu döndürür."""
    serial_no = (serial_no or "").strip()
    if not serial_no:
        return None
    return (
        ServiceTicket.query.join(Device, ServiceTicket.device_id == Device.id)
        .filter(Device.serial_no == serial_no)
        .filter(ServiceTicket.status.notin_(CLOSED_STATUSES))
        .first()
    )


def _clean(value):
    return (value or "").strip() or None


def create_ticket(data, user):
    """Yeni servis kaydı açar; ilk durum geçmişi satırını yazar."""
    device = db.session.get(Device, data.get("device_id"))
    if device is None:
        raise ValueError("Cihaz bulunamadı.")
    complaint = (data.get("complaint") or "").strip()
    if not 10 <= len(complaint) <= 1000:
        raise ValueError("Şikayet 10-1000 karakter olmalıdır.")
    priority = data.get("priority") or "normal"
    if priority not in PRIORITIES:
        raise ValueError("Geçersiz öncelik.")
    ticket = ServiceTicket(
        code=next_code("SRV", ServiceTicket),
        customer_id=device.customer_id,
        device_id=device.id,
        received_by=user.id,
        complaint=complaint,
        intake_condition=_clean(data.get("intake_condition")),
        accessories=_clean(data.get("accessories")),
        priority=priority,
        status="kabul_edildi",
        estimated_delivery=data.get("estimated_delivery"),
    )
    db.session.add(ticket)
    db.session.flush()
    db.session.add(
        StatusHistory(
            ticket_id=ticket.id, from_status=None, to_status="kabul_edildi",
            changed_by=user.id, note="Servis kaydı açıldı.",
        )
    )
    db.session.commit()
    status_service.run_hooks(ticket, None, "kabul_edildi")
    return ticket
