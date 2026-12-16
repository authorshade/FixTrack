from flask import Blueprint

bp = Blueprint("inventory", __name__, url_prefix="/inventory")

from app.blueprints.inventory import (
    routes_orders,
    routes_parts,
    routes_suppliers,
    routes_usage,
)
