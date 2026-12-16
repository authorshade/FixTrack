from app.extensions import db
from app.models import Notification
from app.services import status_service

# Gerçek SMS/e-posta gönderilmez; mesajlar yalnızca kayıt olarak tutulur.
TEMPLATES = {
    "kabul_edildi": "{code} kodlu {device} cihazınız servisimize kabul edildi.",
    "teshis_bekliyor": "{code} kodlu {device} cihazınız teşhis için sıraya alındı.",
    "musteri_onayi_bekliyor": "{code} kodlu {device} için teşhis tamamlandı. Teklif onayınız bekleniyor.",
    "parca_bekliyor": "{code} kodlu {device} için yedek parça bekleniyor.",
    "onarimda": "{code} kodlu {device} cihazınızın onarımı başladı.",
    "test_ediliyor": "{code} kodlu {device} cihazınız test ediliyor.",
    "hazir": "{code} kodlu {device} cihazınız hazır. Teslim alabilirsiniz.",
    "teslim_edildi": "{code} kodlu {device} cihazınız teslim edildi. İyi günler dileriz.",
    "reddedildi": "{code} kodlu {device} için teklif reddedildi. Cihazınızı teslim alabilirsiniz.",
    "onarilamadi": "{code} kodlu {device} cihazı onarılamadı. Teslim alabilirsiniz.",
    "iptal": "{code} kodlu {device} servis kaydı iptal edildi.",
}


class BaseGateway:
    def send(self, channel, recipient, message):
        raise NotImplementedError


class ConsoleGateway(BaseGateway):
    """Test ve yerel kullanım için: gönderim yapmaz, başarılı sayar."""

    def send(self, channel, recipient, message):
        return True


GATEWAY = ConsoleGateway()


def _device_name(ticket):
    return " ".join(p for p in (ticket.device.brand, ticket.device.model) if p) or "cihaz"


def notify_status(ticket, from_status, to_status):
    template = TEMPLATES.get(to_status)
    if template is None:
        return
    customer = ticket.customer
    message = "Sayın %s, " % customer.full_name + template.format(
        code=ticket.code, device=_device_name(ticket)
    )
    recipients = []
    if customer.phone:
        recipients.append(("sms", customer.phone))
    if customer.email:
        recipients.append(("email", customer.email))
    for channel, recipient in recipients:
        ok = GATEWAY.send(channel, recipient, message)
        db.session.add(
            Notification(
                ticket_id=ticket.id, customer_id=customer.id, channel=channel,
                template_key=to_status, message=message,
                status="gonderildi" if ok else "hata",
            )
        )
    db.session.commit()


def register_hooks():
    if notify_status not in status_service.POST_CHANGE_HOOKS:
        status_service.POST_CHANGE_HOOKS.append(notify_status)
