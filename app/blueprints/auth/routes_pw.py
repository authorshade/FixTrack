from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required, logout_user
from flask_wtf import FlaskForm
from wtforms import PasswordField
from wtforms.validators import DataRequired, EqualTo, Length

from app.extensions import db
from app.models import User

from . import bp


class PasswordForm(FlaskForm):
    old_password = PasswordField("Mevcut Parola", validators=[DataRequired("Mevcut parola boş olamaz.")])
    new_password = PasswordField(
        "Yeni Parola",
        validators=[DataRequired("Yeni parola boş olamaz."), Length(8, 128, "Parola en az 8 karakter olmalıdır.")],
    )
    confirm_password = PasswordField(
        "Yeni Parola (Tekrar)",
        validators=[EqualTo("new_password", message="Yeni parolalar eşleşmiyor.")],
    )


@bp.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    form = PasswordForm()
    if form.validate_on_submit():
        user = db.session.get(User, current_user.id)
        if not user.check_password(form.old_password.data):
            form.old_password.errors.append("Mevcut parola hatalı.")
        elif form.old_password.data == form.new_password.data:
            form.new_password.errors.append("Yeni parola mevcut parolanın aynısı olamaz.")
        else:
            user.set_password(form.new_password.data)
            db.session.commit()
            flash("Parola güncellendi.", "success")
            logout_user()
            return redirect(url_for("auth.login"))
    return render_template("auth/password.html", form=form)
