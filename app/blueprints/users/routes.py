from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.blueprints.users.forms import UserForm
from app.extensions import db
from app.models import User
from app.utils.decorators import role_required

from . import bp


@bp.route("/")
@login_required
@role_required("admin")
def list_users():
    users = User.query.order_by(User.username).all()
    return render_template("users/list.html", users=users)


@bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def new_user():
    form = UserForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        if User.query.filter_by(username=username).first():
            form.username.errors.append("Bu kullanıcı adı zaten kullanılıyor.")
        else:
            user = User(
                username=username,
                full_name=form.full_name.data.strip(),
                email=(form.email.data or "").strip() or None,
                role=form.role.data,
                is_active=True,
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Kullanıcı oluşturuldu.", "success")
            return redirect(url_for("users.list_users"))
    return render_template("users/form.html", form=form, title="Yeni Kullanıcı")


@bp.route("/<int(max=2147483647):user_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_user(user_id):
    user = db.session.get(User, user_id) or abort(404)
    form = UserForm(obj=user)
    form.editing_user = user
    if request.method == "GET":
        form.email.data = user.email or ""
    if form.validate_on_submit():
        username = form.username.data.strip()
        other = User.query.filter(User.username == username, User.id != user.id).first()
        if other:
            form.username.errors.append("Bu kullanıcı adı zaten kullanılıyor.")
        else:
            user.username = username
            user.full_name = form.full_name.data.strip()
            user.email = (form.email.data or "").strip() or None
            if user.id == current_user.id and form.role.data != "admin":
                flash("Kendi yönetici yetkinizi kaldıramazsınız.", "error")
                return redirect(url_for("users.list_users"))
            user.role = form.role.data
            if form.password.data:
                user.set_password(form.password.data)
            db.session.commit()
            flash("Kullanıcı güncellendi.", "success")
            return redirect(url_for("users.list_users"))
    return render_template("users/form.html", form=form, title="Kullanıcı Düzenle")


@bp.post("/<int(max=2147483647):user_id>/toggle")
@login_required
@role_required("admin")
def toggle_user(user_id):
    user = db.session.get(User, user_id) or abort(404)
    if user.id == current_user.id:
        flash("Kendi hesabınızı devre dışı bırakamazsınız.", "error")
        return redirect(url_for("users.list_users"))
    user.is_active = not user.is_active
    db.session.commit()
    durum = "aktif" if user.is_active else "pasif"
    flash(f"{user.username} {durum} yapıldı.", "success")
    return redirect(url_for("users.list_users"))
