from flask import Blueprint, render_template
from flask_login import login_required

from app.models import Notification
from app.utils.decorators import role_required
from app.utils.numbers import page_arg

bp = Blueprint("notifications", __name__, url_prefix="/notifications")


@bp.route("/")
@login_required
@role_required("admin", "reception")
def list_notifications():
    page = page_arg()
    pagination = Notification.query.order_by(Notification.id.desc()).paginate(
        page=page, per_page=25, error_out=False
    )
    return render_template("notifications/list.html", pagination=pagination)
