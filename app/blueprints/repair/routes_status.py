from flask import abort, request
from flask_login import current_user, login_required

from app.services import repair_service, status_service
from app.utils.decorators import role_required

from . import bp
from .helpers import load_ticket, run


@bp.post("/<int(max=2147483647):ticket_id>/status")
@login_required
@role_required("admin", "reception", "technician")
def change_ticket_status(ticket_id):
    ticket = load_ticket(ticket_id)
    if current_user.role != "reception" and not repair_service.can_work(ticket, current_user):
        abort(403)
    to_status = request.form.get("to_status")
    note = request.form.get("note")

    def action():
        if to_status not in repair_service.manual_targets(ticket):
            raise ValueError("Bu durum bu formdan seçilemez.")
        status_service.change_status(ticket, to_status, current_user, note)

    return run(action, ticket, "Durum güncellendi.")


@bp.post("/<int(max=2147483647):ticket_id>/notes")
@login_required
@role_required("admin", "reception", "technician")
def add_note(ticket_id):
    ticket = load_ticket(ticket_id)
    if current_user.role == "technician" and ticket.technician_id != current_user.id:
        abort(403)
    return run(
        lambda: repair_service.add_note(ticket, current_user, request.form.get("body")),
        ticket, "Not eklendi.",
    )
