from flask import abort, render_template, request
from flask_login import current_user, login_required

from app.constants import PAYMENT_METHODS, STATUSES
from app.extensions import db
from app.models import Customer, Device, Part, ServiceTicket
from app.services import repair_service, status_service
from app.utils.decorators import role_required
from app.utils.numbers import page_arg
from app.utils.search import search_filter

from . import bp

PER_PAGE = 20
VIEW_ROLES = ("admin", "reception", "technician")


def _get_ticket(ticket_id):
    ticket = db.session.get(ServiceTicket, ticket_id) or abort(404)
    if current_user.role == "technician" and ticket.technician_id != current_user.id:
        abort(403)
    return ticket


@bp.route("/")
@login_required
@role_required(*VIEW_ROLES)
def list_tickets():
    status = request.args.get("status", "")
    q = (request.args.get("q") or "").strip()
    query = (
        ServiceTicket.query.join(Customer, ServiceTicket.customer_id == Customer.id)
        .join(Device, ServiceTicket.device_id == Device.id)
    )
    if current_user.role == "technician":
        query = query.filter(ServiceTicket.technician_id == current_user.id)
    if status in STATUSES:
        query = query.filter(ServiceTicket.status == status)
    if q:
        query = query.filter(search_filter(
            q, [ServiceTicket.code, Customer.full_name, Device.serial_no, Device.brand, Device.model],
            [Customer.phone],
        ))
    page = page_arg()
    pagination = query.order_by(ServiceTicket.id.desc()).paginate(
        page=page, per_page=PER_PAGE, error_out=False
    )
    return render_template(
        "tickets/list.html", pagination=pagination, q=q, status=status,
        statuses=STATUSES,
    )


@bp.route("/<int(max=2147483647):ticket_id>")
@login_required
@role_required(*VIEW_ROLES)
def ticket_detail(ticket_id):
    ticket = _get_ticket(ticket_id)
    return render_template(
        "tickets/detail.html", ticket=ticket,
        transitions=repair_service.manual_targets(ticket),
        technicians=status_service.active_technicians(),
        parts=Part.query.filter_by(is_active=True).order_by(Part.name).all(),
        payment_methods=PAYMENT_METHODS,
    )


@bp.route("/<int(max=2147483647):ticket_id>/receipt")
@login_required
@role_required("admin", "reception")
def ticket_receipt(ticket_id):
    ticket = _get_ticket(ticket_id)
    return render_template("tickets/receipt.html", ticket=ticket)
