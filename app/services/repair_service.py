
from app.extensions import db
from app.models import Diagnosis, TicketNote
from app.services import status_service
from app.utils.numbers import parse_money

# Bu geçişlerin kendi akışı var; genel durum formundan yapılamaz.
RESERVED = {"teslim_edildi"}
ONLY_CANCEL = {"teshis_bekliyor", "musteri_onayi_bekliyor"}


def can_work(ticket, user):
    """Admin veya kaydın atanmış teknisyeni iş yapabilir."""
    if user.role == "admin":
        return True
    return user.role == "technician" and ticket.technician_id == user.id


def manual_targets(ticket):
    targets = [s for s in status_service.allowed_transitions(ticket) if s not in RESERVED]
    if ticket.status in ONLY_CANCEL:
        targets = [s for s in targets if s == "iptal"]
    return targets


def _money(value):
    return parse_money(value, "İşçilik tutarı")


def save_diagnosis(ticket, user, data):
    """BR2: atanmış teknisyen olmadan teşhis yok."""
    if ticket.technician_id is None:
        raise ValueError("Önce teknisyen atanmalıdır.")
    if ticket.status != "teshis_bekliyor":
        raise ValueError("Bu kayıt teşhis aşamasında değil.")
    findings = (data.get("findings") or "").strip()
    if len(findings) < 5:
        raise ValueError("Teşhis bulguları en az 5 karakter olmalıdır.")
    repairable = data.get("repairable") == "1"
    labor = _money(data.get("labor_cost") or "0")
    diag = ticket.diagnosis or Diagnosis(ticket_id=ticket.id)
    diag.technician_id = ticket.technician_id
    diag.findings = findings
    diag.fault_category = (data.get("fault_category") or "").strip() or None
    diag.labor_cost = labor
    diag.repairable = repairable
    db.session.add(diag)
    db.session.commit()
    target = "musteri_onayi_bekliyor" if repairable else "onarilamadi"
    note = "Teşhis girildi." if repairable else "Cihaz onarılamaz bulundu."
    status_service.change_status(ticket, target, user, note)


def set_approval(ticket, user, decision):
    """Müşteri onayı: onay -> onarımda, red -> reddedildi."""
    if ticket.status != "musteri_onayi_bekliyor":
        raise ValueError("Bu kayıt müşteri onayı beklemiyor.")
    if decision == "onay":
        ticket.customer_approval = "onaylandi"
        status_service.change_status(ticket, "onarimda", user, "Müşteri teklifi onayladı.")
    elif decision == "red":
        ticket.customer_approval = "reddedildi"
        status_service.change_status(ticket, "reddedildi", user, "Müşteri teklifi reddetti.")
    else:
        raise ValueError("Geçersiz karar.")


def add_note(ticket, user, body):
    body = (body or "").strip()
    if not body:
        raise ValueError("Not boş olamaz.")
    if len(body) > 1000:
        raise ValueError("Not en fazla 1000 karakter olabilir.")
    db.session.add(TicketNote(ticket_id=ticket.id, user_id=user.id, body=body))
    db.session.commit()
