from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.blueprints.inventory.forms_supplier import SupplierForm
from app.extensions import db
from app.models import Supplier
from app.utils.decorators import role_required

from . import bp

MANAGE = ("admin", "warehouse")


def _fill(supplier, form):
    supplier.name = form.name.data.strip()
    supplier.phone = form.phone.data or None
    supplier.email = (form.email.data or "").strip() or None
    supplier.address = (form.address.data or "").strip() or None
    supplier.is_active = form.is_active.data


@bp.route("/suppliers")
@login_required
@role_required(*MANAGE)
def list_suppliers():
    suppliers = Supplier.query.order_by(Supplier.name).all()
    return render_template("inventory/suppliers_list.html", suppliers=suppliers)


@bp.route("/suppliers/new", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE)
def new_supplier():
    form = SupplierForm()
    if form.validate_on_submit():
        supplier = Supplier()
        _fill(supplier, form)
        db.session.add(supplier)
        db.session.commit()
        flash("Tedarikçi eklendi.", "success")
        return redirect(url_for("inventory.list_suppliers"))
    return render_template("inventory/supplier_form.html", form=form, title="Yeni Tedarikçi")


@bp.route("/suppliers/<int(max=2147483647):supplier_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE)
def edit_supplier(supplier_id):
    supplier = db.session.get(Supplier, supplier_id) or abort(404)
    form = SupplierForm(obj=supplier)
    if request.method == "GET":
        form.email.data = supplier.email or ""
        form.address.data = supplier.address or ""
    if form.validate_on_submit():
        _fill(supplier, form)
        db.session.commit()
        flash("Tedarikçi güncellendi.", "success")
        return redirect(url_for("inventory.list_suppliers"))
    return render_template("inventory/supplier_form.html", form=form, title="Tedarikçi Düzenle")
