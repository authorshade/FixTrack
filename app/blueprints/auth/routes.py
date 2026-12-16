from urllib.parse import urlparse

from flask import redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.blueprints.auth.forms import LoginForm
from app.models import User
from app.utils.ratelimit import too_many

from . import bp


def _safe_next(target):
    """Yalnızca site içi yollara yönlendirir (açık yönlendirmeyi engeller)."""
    if not target or not target.startswith("/") or target.startswith("//"):
        return None
    parsed = urlparse(target)
    return target if not parsed.netloc and not parsed.scheme and "\\" not in target else None


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        key = "login:%s:%s" % (request.remote_addr, form.username.data.strip().lower())
        if too_many(key, limit=8, window=300):
            form.password.errors.append("Çok fazla deneme yapıldı. Birkaç dakika sonra tekrar deneyin.")
            return render_template("auth/login.html", form=form), 429
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user is None or not user.check_password(form.password.data):
            form.password.errors.append("Kullanıcı adı veya parola hatalı.")
        elif not user.is_active:
            form.password.errors.append("Bu hesap devre dışı bırakılmış.")
        else:
            login_user(user)
            session.permanent = True
            next_url = _safe_next(request.args.get("next"))
            if next_url:
                return redirect(next_url)
            return redirect(url_for("main.index"))

    return render_template("auth/login.html", form=form)


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
