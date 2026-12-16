from flask import abort, flash, redirect, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Part, ServiceTicket, TicketPart
from app.services import repair_service, usage_service
from app.utils.actions import attempt
from app.utils.decorators import role_required
from app.utils.numbers import int_arg

from . import bp


def _ticket_for_work(ticket_id):
    ticket = db.session.get(ServiceTicket, ticket_id) or abort(404)
    if not repair_service.can_work(ticket, current_user):
        abort(403)
    return ticket


def _back(ticket):
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket.id))


@bp.post("/ticket/<int(max=2147483647):ticket_id>/parts")
@login_required
@role_required("admin", "technician")
def add_ticket_part(ticket_id):
    ticket = _ticket_for_work(ticket_id)
    part = db.session.get(Part, int_arg(request.form, "part_id") or 0)
    qty = int_arg(request.form, "qty")

    def action():
        if part is None:
            raise ValueError("Parça seçin.")
        if qty is None:
            raise ValueError("Adet bir sayı olmalıdır.")
        usage_service.use_part(ticket, part, qty, current_user)

    attempt(action, "Parça eklendi, stoktan düşüldü.")
    return _back(ticket)


@bp.post("/ticket/<int(max=2147483647):ticket_id>/parts/<int(max=2147483647):line_id>/remove")
@login_required
@role_required("admin", "technician")
def remove_ticket_part(ticket_id, line_id):
    ticket = _ticket_for_work(ticket_id)
    line = db.session.get(TicketPart, line_id)
    if line is None:
        flash("Kayıt bulunamadı.", "error")
        return _back(ticket)
    attempt(lambda: usage_service.return_part(ticket, line, current_user), "Parça iade edildi.")
    return _back(ticket)
