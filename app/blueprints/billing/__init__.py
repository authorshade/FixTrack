from flask import Blueprint

bp = Blueprint("billing", __name__, url_prefix="/billing")

from app.blueprints.billing import (
    routes_actions,
    routes_view,
)
