from flask import abort, request
from flask_login import current_user, login_required

from app.services import repair_service
from app.utils.decorators import role_required

from . import bp
from .helpers import load_ticket, run


@bp.post("/<int(max=2147483647):ticket_id>/diagnosis")
@login_required
@role_required("admin", "technician")
def save_diagnosis(ticket_id):
    ticket = load_ticket(ticket_id)
    if not repair_service.can_work(ticket, current_user):
        abort(403)
    return run(
        lambda: repair_service.save_diagnosis(ticket, current_user, request.form),
        ticket, "Teşhis kaydedildi.",
    )


@bp.post("/<int(max=2147483647):ticket_id>/approval")
@login_required
@role_required("admin", "reception")
def set_approval(ticket_id):
    ticket = load_ticket(ticket_id)
    return run(
        lambda: repair_service.set_approval(
            ticket, current_user, request.form.get("decision")
        ),
        ticket, "Müşteri kararı kaydedildi.",
    )
