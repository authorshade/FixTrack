from flask import request
from flask_login import current_user, login_required

from app.extensions import db
from app.models import User
from app.services import status_service
from app.utils.decorators import role_required
from app.utils.numbers import int_arg

from . import bp
from .helpers import load_ticket, run


@bp.post("/<int(max=2147483647):ticket_id>/assign")
@login_required
@role_required("admin", "reception")
def assign(ticket_id):
    ticket = load_ticket(ticket_id)
    tech = db.session.get(User, int_arg(request.form, "technician_id") or 0)
    return run(
        lambda: status_service.assign_technician(ticket, tech, current_user),
        ticket, "Teknisyen atandı.",
    )
