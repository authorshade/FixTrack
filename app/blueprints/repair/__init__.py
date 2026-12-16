from flask import Blueprint

bp = Blueprint("repair", __name__, url_prefix="/repair")

from app.blueprints.repair import (
    routes_assign,
    routes_diag,
    routes_status,
)
