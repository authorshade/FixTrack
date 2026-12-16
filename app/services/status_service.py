from app.constants import STATUSES, TRANSITIONS
from app.extensions import db
from app.models import StatusHistory, User
from app.services import usage_service

POST_CHANGE_HOOKS = []


def run_hooks(ticket, from_status, to_status):
    """Durum değişince çalışan kancalar (ör. bildirim). Hata ana akışı bozmaz."""
    for hook in POST_CHANGE_HOOKS:
        try:
            hook(ticket, from_status, to_status)
        except Exception:  # noqa: BLE001
            db.session.rollback()


def allowed_transitions(ticket):
    return list(TRANSITIONS.get(ticket.status, ()))


def change_status(ticket, to_status, user, note=""):
    """Tanımlı geçişe izin verir, geçmişe yazar, bildirim kancalarını çalıştırır."""
    if to_status not in STATUSES:
        raise ValueError("Geçersiz durum.")
    if to_status not in TRANSITIONS.get(ticket.status, ()):
        raise ValueError("Bu durum geçişine izin verilmiyor.")
    if to_status == "iptal":
        usage_service.release_parts(ticket, user)
    from_status = ticket.status
    ticket.status = to_status
    db.session.add(
        StatusHistory(
            ticket_id=ticket.id, from_status=from_status, to_status=to_status,
            changed_by=user.id, note=(note or "").strip() or None,
        )
    )
    db.session.commit()
    run_hooks(ticket, from_status, to_status)


def assign_technician(ticket, tech, user):
    """Teknisyen atar; kabul_edildi ise teşhis bekliyor durumuna geçirir."""
    if tech is None or tech.role != "technician" or not tech.is_active:
        raise ValueError("Geçerli bir teknisyen seçin.")
    if ticket.status not in ("kabul_edildi", "teshis_bekliyor"):
        raise ValueError("Bu aşamada teknisyen atanamaz.")
    ticket.technician_id = tech.id
    db.session.commit()
    if ticket.status == "kabul_edildi":
        change_status(ticket, "teshis_bekliyor", user, "Teknisyen atandı: " + tech.full_name)


def active_technicians():
    return (
        User.query.filter_by(role="technician", is_active=True)
        .order_by(User.full_name).all()
    )
