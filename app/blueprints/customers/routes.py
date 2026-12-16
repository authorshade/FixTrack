from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.blueprints.customers.forms import CustomerForm
from app.extensions import db
from app.models import Customer
from app.utils.decorators import role_required
from app.utils.numbers import page_arg
from app.utils.search import search_filter

from . import bp


@bp.route("/")
@login_required
@role_required("admin", "reception", "technician")
def list_customers():
    q = (request.args.get("q") or "").strip()
    query = Customer.query
    if q:
        query = query.filter(search_filter(q, [Customer.full_name], [Customer.phone]))
    page = page_arg()
    pagination = query.order_by(Customer.full_name).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template("customers/list.html", pagination=pagination, q=q)


@bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required("admin", "reception")
def new_customer():
    form = CustomerForm()
    if form.validate_on_submit():
        customer = Customer(
            full_name=form.full_name.data.strip(),
            phone=form.phone.data,
            email=(form.email.data or "").strip() or None,
            address=(form.address.data or "").strip() or None,
            notes=(form.notes.data or "").strip() or None,
            is_active=True,
        )
        db.session.add(customer)
        db.session.commit()
        flash("Müşteri oluşturuldu.", "success")
        return redirect(url_for("customers.list_customers"))
    return render_template("customers/form.html", form=form, title="Yeni Müşteri")


@bp.route("/<int(max=2147483647):customer_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin", "reception")
def edit_customer(customer_id):
    customer = db.session.get(Customer, customer_id) or abort(404)
    form = CustomerForm(obj=customer)
    if request.method == "GET":
        form.email.data = customer.email or ""
        form.address.data = customer.address or ""
        form.notes.data = customer.notes or ""
    if form.validate_on_submit():
        customer.full_name = form.full_name.data.strip()
        customer.phone = form.phone.data
        customer.email = (form.email.data or "").strip() or None
        customer.address = (form.address.data or "").strip() or None
        customer.notes = (form.notes.data or "").strip() or None
        db.session.commit()
        flash("Müşteri güncellendi.", "success")
        return redirect(url_for("customers.list_customers"))
    return render_template("customers/form.html", form=form, title="Müşteri Düzenle")
