from flask import abort, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.blueprints.inventory.forms_order import OrderForm
from app.extensions import db
from app.models import Part, PartOrder, Supplier
from app.services import order_service
from app.utils.actions import attempt
from app.utils.decorators import role_required
from app.utils.numbers import int_arg, page_arg

from . import bp

MANAGE = ("admin", "warehouse")


@bp.route("/orders")
@login_required
@role_required(*MANAGE)
def list_orders():
    page = page_arg()
    pagination = PartOrder.query.order_by(PartOrder.id.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template("inventory/orders_list.html", pagination=pagination)


@bp.route("/orders/new", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE)
def new_order():
    form = OrderForm()
    if request.method == "GET":
        part = db.session.get(Part, int_arg(request.args, "part_id") or 0)
        if part:
            form.part_id.data = part.id
            form.supplier_id.data = part.supplier_id
            form.qty.data = max(part.min_stock * 2 - part.stock_qty, 1)
    if form.validate_on_submit():
        ok = attempt(
            lambda: order_service.create_order(
                db.session.get(Supplier, form.supplier_id.data),
                db.session.get(Part, form.part_id.data),
                form.qty.data, current_user,
            ),
            "Sipariş oluşturuldu.",
        )
        if ok:
            return redirect(url_for("inventory.list_orders"))
    return render_template("inventory/order_form.html", form=form)


@bp.post("/orders/<int(max=2147483647):order_id>/receive")
@login_required
@role_required(*MANAGE)
def receive_order(order_id):
    order = db.session.get(PartOrder, order_id) or abort(404)
    attempt(lambda: order_service.receive_order(order, current_user), "Sipariş teslim alındı, stok güncellendi.")
    return redirect(url_for("inventory.list_orders"))


@bp.post("/orders/<int(max=2147483647):order_id>/cancel")
@login_required
@role_required(*MANAGE)
def cancel_order(order_id):
    order = db.session.get(PartOrder, order_id) or abort(404)
    attempt(lambda: order_service.cancel_order(order), "Sipariş iptal edildi.")
    return redirect(url_for("inventory.list_orders"))
