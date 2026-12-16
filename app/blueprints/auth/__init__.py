from flask import Blueprint

from app.extensions import db, login_manager

bp = Blueprint("auth", __name__, url_prefix="/auth")


@login_manager.user_loader
def load_user(user_id):
    from app.models import User

    user = db.session.get(User, int(user_id))
    return user if user is not None and user.is_active else None


from app.blueprints.auth import (
    routes,
    routes_pw,
)
