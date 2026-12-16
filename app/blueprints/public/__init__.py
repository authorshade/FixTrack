from flask import Blueprint, render_template, request

from app.models import ServiceTicket
from app.utils.ratelimit import too_many

bp = Blueprint("public", __name__, url_prefix="/takip")

NOT_FOUND = "Bu bilgilerle eşleşen bir kayıt bulunamadı."


def _find(code, last4):
    ticket = ServiceTicket.query.filter_by(code=(code or "").strip().upper()).first()
    phone = (ticket.customer.phone or "") if ticket else ""
    if ticket and len(last4) == 4 and phone.endswith(last4):
        return ticket
    return None


@bp.route("/", methods=["GET", "POST"])
def lookup():
    if request.method == "GET":
        return render_template("public/lookup.html", message=None)
    if too_many("takip:" + (request.remote_addr or "?")):
        return render_template(
            "public/lookup.html", message="Çok fazla deneme yaptınız. Bir dakika sonra tekrar deneyin."
        ), 429
    code = (request.form.get("code") or "").strip().upper()
    if too_many("takipkod:" + code, limit=10, window=3600):
        return render_template(
            "public/lookup.html", message="Bu kod için çok fazla deneme yapıldı. Daha sonra tekrar deneyin."
        ), 429
    ticket = _find(request.form.get("code"), (request.form.get("last4") or "").strip())
    if ticket is None:
        return render_template("public/lookup.html", message=NOT_FOUND)
    return render_template("public/result.html", ticket=ticket)
