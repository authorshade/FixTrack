from flask import render_template
from flask_login import current_user, login_required

from app.services import report_service

from . import bp


@bp.route("/dashboard")
@login_required
def dashboard():
    show_money = current_user.role in ("admin", "reception")
    return render_template(
        "reports/dashboard.html",
        kpi=report_service.kpis(current_user),
        status_data=report_service.status_distribution(current_user),
        revenue_data=report_service.monthly_revenue() if show_money else None,
    )
