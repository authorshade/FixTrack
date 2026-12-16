from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.blueprints.inventory.forms import PartForm
from app.extensions import db
from app.models import Part
from app.services import stock_service
from app.utils.actions import attempt
from app.utils.decorators import role_required
from app.utils.numbers import int_arg, page_arg
from app.utils.search import search_filter

from . import bp

MANAGE = ("admin", "warehouse")


@bp.route("/parts")
@login_required
@role_required("admin", "warehouse", "technician")
def list_parts():
    q = (request.args.get("q") or "").strip()
    low = request.args.get("low") == "1"
    query = Part.query
    if q:
        query = query.filter(search_filter(q, [Part.name, Part.sku, Part.category]))
    if low:
        query = query.filter(Part.is_active.is_(True), Part.stock_qty <= Part.min_stock)
    page = page_arg()
    pagination = query.order_by(Part.name).paginate(page=page, per_page=20, error_out=False)
    return render_template("inventory/parts_list.html", pagination=pagination, q=q, low=low)


def _fill(part, form):
    part.sku = form.sku.data
    part.name = form.name.data.strip()
    part.category = (form.category.data or "").strip() or None
    part.unit_cost = form.unit_cost.data
    part.sale_price = form.sale_price.data
    part.min_stock = form.min_stock.data
    part.supplier_id = form.supplier_id.data or None
    part.is_active = form.is_active.data


@bp.route("/parts/new", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE)
def new_part():
    form = PartForm()
    if form.validate_on_submit():
        part = Part(stock_qty=form.stock_qty.data)
        _fill(part, form)
        db.session.add(part)
        db.session.commit()
        flash("Parça eklendi.", "success")
        return redirect(url_for("inventory.list_parts"))
    return render_template("inventory/part_form.html", form=form, title="Yeni Parça", editing=False)


@bp.route("/parts/<int(max=2147483647):part_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE)
def edit_part(part_id):
    part = db.session.get(Part, part_id) or abort(404)
    form = PartForm(obj=part)
    form.editing_part = part
    if request.method == "GET":
        form.supplier_id.data = part.supplier_id or 0
    if form.validate_on_submit():
        _fill(part, form)
        db.session.commit()
        flash("Parça güncellendi.", "success")
        return redirect(url_for("inventory.list_parts"))
    return render_template("inventory/part_form.html", form=form, title="Parça Düzenle", editing=True)


@bp.post("/parts/<int(max=2147483647):part_id>/stock")
@login_required
@role_required(*MANAGE)
def adjust_stock(part_id):
    part = db.session.get(Part, part_id) or abort(404)
    mode = request.form.get("mode")
    qty = int_arg(request.form, "qty")
    note = request.form.get("note")

    def action():
        if qty is None:
            raise ValueError("Adet bir sayı olmalıdır.")
        if mode == "add":
            stock_service.add_stock(part, qty, current_user, note or "Elle stok girişi")
        else:
            stock_service.adjust(part, qty, current_user, note)

    attempt(action, "Stok güncellendi.")
    return redirect(url_for("inventory.list_parts"))
