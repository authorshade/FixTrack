from flask import render_template
from flask_login import current_user, login_required

from app.models import ServiceTicket
from app.utils.decorators import role_required

from . import bp

BOARD_STATUSES = (
    "kabul_edildi", "teshis_bekliyor", "musteri_onayi_bekliyor",
    "parca_bekliyor", "onarimda", "test_ediliyor", "hazir",
)


@bp.route("/board")
@login_required
@role_required("admin", "technician")
def board():
    query = ServiceTicket.query.filter(ServiceTicket.status.in_(BOARD_STATUSES))
    if current_user.role == "technician":
        query = query.filter(ServiceTicket.technician_id == current_user.id)
    columns = {s: [] for s in BOARD_STATUSES}
    for ticket in query.order_by(ServiceTicket.priority, ServiceTicket.id):
        columns[ticket.status].append(ticket)
    return render_template("tickets/board.html", columns=columns)
