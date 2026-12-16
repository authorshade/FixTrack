from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.blueprints.devices.forms import DeviceForm
from app.extensions import db
from app.models import Customer, Device
from app.utils.decorators import role_required

from . import bp


def _apply(device, form):
    """Form alanlarını cihaza yazar; boş değerler None olur."""
    device.type = form.type.data
    for name in ("brand", "model", "serial_no", "color", "notes"):
        setattr(device, name, (getattr(form, name).data or "").strip() or None)


def _serial_taken(form, customer_id, device_id=None):
    """Aynı müşteride aynı seri numaralı ikinci cihaz açılmasını engeller."""
    serial = (form.serial_no.data or "").strip()
    if not serial:
        return False
    query = Device.query.filter(
        Device.customer_id == customer_id, db.func.lower(Device.serial_no) == serial.lower()
    )
    if device_id:
        query = query.filter(Device.id != device_id)
    if query.first() is None:
        return False
    form.serial_no.errors.append("Bu müşteride aynı seri numaralı bir cihaz zaten kayıtlı.")
    return True


@bp.route("/new/<int(max=2147483647):customer_id>", methods=["GET", "POST"])
@login_required
@role_required("admin", "reception")
def new_device(customer_id):
    customer = db.session.get(Customer, customer_id) or abort(404)
    form = DeviceForm()
    if form.validate_on_submit() and not _serial_taken(form, customer.id):
        device = Device(customer_id=customer.id)
        _apply(device, form)
        db.session.add(device)
        db.session.commit()
        flash("Cihaz eklendi.", "success")
        return redirect(url_for("customers.customer_detail", customer_id=customer.id))
    return render_template(
        "devices/form.html", form=form, title="Yeni Cihaz", customer=customer
    )


@bp.route("/<int(max=2147483647):device_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin", "reception")
def edit_device(device_id):
    device = db.session.get(Device, device_id) or abort(404)
    form = DeviceForm(obj=device)
    if request.method == "GET":
        form.brand.data = device.brand or ""
        form.model.data = device.model or ""
        form.serial_no.data = device.serial_no or ""
        form.color.data = device.color or ""
        form.notes.data = device.notes or ""
    if form.validate_on_submit() and not _serial_taken(form, device.customer_id, device.id):
        _apply(device, form)
        db.session.commit()
        flash("Cihaz güncellendi.", "success")
        return redirect(url_for("customers.customer_detail", customer_id=device.customer_id))
    return render_template(
        "devices/form.html", form=form, title="Cihaz Düzenle", customer=device.owner
    )
