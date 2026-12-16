from flask import Blueprint

bp = Blueprint("tickets", __name__, url_prefix="/tickets")

from app.blueprints.tickets import (
    routes_board,
    routes_new,
    routes_view,
)
