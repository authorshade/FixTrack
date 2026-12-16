from flask import abort, render_template, request
from flask_login import login_required

from app.constants import PAYMENT_METHODS
from app.extensions import db
from app.models import Invoice
from app.utils.decorators import role_required
from app.utils.numbers import page_arg

from . import bp

INVOICE_STATUS_LABELS = {"odenmedi": "Ödenmedi", "kismi": "Kısmi Ödendi", "odendi": "Ödendi"}


@bp.app_context_processor
def invoice_labels():
    return {"INVOICE_STATUS_LABELS": INVOICE_STATUS_LABELS}


@bp.route("/")
@login_required
@role_required("admin", "reception")
def list_invoices():
    status = request.args.get("status", "")
    query = Invoice.query
    if status in INVOICE_STATUS_LABELS:
        query = query.filter(Invoice.status == status)
    page = page_arg()
    pagination = query.order_by(Invoice.id.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template("billing/list.html", pagination=pagination, status=status)


@bp.route("/<int(max=2147483647):invoice_id>")
@login_required
@role_required("admin", "reception")
def invoice_detail(invoice_id):
    invoice = db.session.get(Invoice, invoice_id) or abort(404)
    return render_template("billing/detail.html", invoice=invoice, payment_methods=PAYMENT_METHODS)


@bp.route("/<int(max=2147483647):invoice_id>/print")
@login_required
@role_required("admin", "reception")
def invoice_print(invoice_id):
    invoice = db.session.get(Invoice, invoice_id) or abort(404)
    return render_template("billing/invoice_print.html", invoice=invoice)
