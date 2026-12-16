from flask import abort, redirect, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Invoice, ServiceTicket
from app.services import billing_service
from app.utils.actions import attempt
from app.utils.decorators import role_required

from . import bp

ROLES = ("admin", "reception")


def _ticket_back(ticket):
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket.id))


@bp.post("/ticket/<int(max=2147483647):ticket_id>/invoice")
@login_required
@role_required(*ROLES)
def create_invoice(ticket_id):
    ticket = db.session.get(ServiceTicket, ticket_id) or abort(404)
    attempt(lambda: billing_service.create_invoice(ticket, current_user), "Fatura kesildi.")
    return _ticket_back(ticket)


@bp.post("/invoice/<int(max=2147483647):invoice_id>/payment")
@login_required
@role_required(*ROLES)
def add_payment(invoice_id):
    invoice = db.session.get(Invoice, invoice_id) or abort(404)
    attempt(
        lambda: billing_service.add_payment(
            invoice, request.form.get("amount"), request.form.get("method"), current_user
        ),
        "Ödeme kaydedildi.",
    )
    if request.form.get("back") == "ticket":
        return redirect(url_for("tickets.ticket_detail", ticket_id=invoice.ticket_id))
    return redirect(url_for("billing.invoice_detail", invoice_id=invoice.id))


@bp.post("/ticket/<int(max=2147483647):ticket_id>/deliver")
@login_required
@role_required(*ROLES)
def deliver(ticket_id):
    ticket = db.session.get(ServiceTicket, ticket_id) or abort(404)
    attempt(lambda: billing_service.deliver_ticket(ticket, current_user), "Cihaz teslim edildi.")
    return _ticket_back(ticket)
