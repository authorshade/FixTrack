from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user

bp = Blueprint("main", __name__)


@bp.app_context_processor
def inject_layout():
    from app.utils.menu import inject_layout as _inject

    return _inject()


@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("reports.dashboard"))
    return redirect(url_for("auth.login"))


@bp.app_errorhandler(403)
def error_403(err):
    return render_template("errors/error.html", code=403,
                           message="Bu sayfaya erişim yetkiniz yok."), 403


@bp.app_errorhandler(404)
def error_404(err):
    return render_template("errors/error.html", code=404,
                           message="Aradığınız sayfa bulunamadı."), 404


@bp.app_errorhandler(500)
def error_500(err):
    return render_template("errors/error.html", code=500,
                           message="Sunucu tarafında bir hata oluştu."), 500
