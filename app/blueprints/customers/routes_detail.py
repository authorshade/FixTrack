from flask import abort, render_template
from flask_login import login_required

from app.extensions import db
from app.models import Customer, Device, ServiceTicket
from app.utils.decorators import role_required

from . import bp


@bp.route("/<int(max=2147483647):customer_id>")
@login_required
@role_required("admin", "reception", "technician")
def customer_detail(customer_id):
    customer = db.session.get(Customer, customer_id) or abort(404)
    devices = (
        Device.query.filter_by(customer_id=customer.id)
        .order_by(Device.id.desc())
        .all()
    )
    tickets = (
        ServiceTicket.query.filter_by(customer_id=customer.id)
        .order_by(ServiceTicket.id.desc())
        .limit(50)
        .all()
    )
    return render_template(
        "customers/detail.html", customer=customer, devices=devices, tickets=tickets
    )
