import csv
import io

from flask import Response, abort, render_template, request
from flask_login import login_required

from app.services import report_queries, stock_service
from app.utils.decorators import role_required

from . import bp

EXPORTS = {
    "tickets": ("servis_kayitlari.csv", report_queries.ticket_rows),
    "invoices": ("faturalar.csv", report_queries.invoice_rows),
}


def _safe_cell(value):
    """Excel formülü olarak çalışmasın diye = + - @ ile başlayan metni etkisizleştirir."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


@bp.route("/")
@login_required
@role_required("admin")
def reports_index():
    return render_template(
        "reports/index.html",
        performance=report_queries.technician_performance(),
        brands=report_queries.top_brands(),
        overdue=report_queries.overdue_tickets(),
        low_parts=stock_service.low_stock_parts(),
    )


@bp.route("/export")
@login_required
@role_required("admin")
def export_csv():
    kind = request.args.get("kind", "")
    if kind not in EXPORTS:
        abort(404)
    filename, builder = EXPORTS[kind]
    head, rows = builder()
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(head)
    writer.writerows([[_safe_cell(c) for c in row] for row in rows])
    body = "﻿" + buffer.getvalue()
    return Response(
        body, mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=" + filename},
    )
