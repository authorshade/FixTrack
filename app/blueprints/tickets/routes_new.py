from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.blueprints.tickets.forms import TicketForm
from app.extensions import db
from app.models import Customer, Device
from app.services import ticket_service
from app.utils.decorators import role_required
from app.utils.numbers import int_arg
from app.utils.search import search_filter

from . import bp


def _pick_customer():
    q = (request.args.get("q") or "").strip()
    query = Customer.query.filter_by(is_active=True)
    if q:
        query = query.filter(search_filter(q, [Customer.full_name], [Customer.phone]))
    customers = query.order_by(Customer.full_name).limit(30).all()
    return render_template("tickets/pick_customer.html", customers=customers, q=q)


def _device_label(device):
    parts = [device.brand, device.model, device.serial_no]
    return " ".join(p for p in parts if p) or "Cihaz #%d" % device.id


@bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required("admin", "reception")
def new_ticket():
    customer_id = int_arg(request.args, "customer_id")
    if customer_id is None:
        return _pick_customer()
    customer = db.session.get(Customer, customer_id) or abort(404)
    devices = Device.query.filter_by(customer_id=customer.id).all()
    form = TicketForm()
    form.device_id.choices = [(d.id, _device_label(d)) for d in devices]
    show_duplicate = False
    if form.validate_on_submit():
        device = db.session.get(Device, form.device_id.data)
        existing = ticket_service.open_ticket_for_serial(device.serial_no)
        if existing and not form.confirm_duplicate.data:
            show_duplicate = True
            flash(
                "Bu seri numarasıyla açık bir kayıt var: %s. Devam etmek için kutuyu işaretleyin."
                % existing.code,
                "error",
            )
        else:
            try:
                ticket = ticket_service.create_ticket(form.data, current_user)
            except ValueError as exc:
                flash(str(exc), "error")
            else:
                flash("Servis kaydı açıldı: %s" % ticket.code, "success")
                return redirect(url_for("tickets.ticket_detail", ticket_id=ticket.id))
    return render_template(
        "tickets/new.html", form=form, customer=customer,
        has_devices=bool(devices), show_duplicate=show_duplicate,
    )
