from flask import current_app, url_for
from flask_login import current_user

from app.constants import DEVICE_TYPES, ROLE_LABELS, STATUS_LABELS, VAT_RATE

DEVICE_LABELS = {
    "telefon": "Telefon",
    "bilgisayar": "Bilgisayar",
    "beyaz_esya": "Beyaz Eşya",
    "diger": "Diğer",
}

ALL_ROLES = ("admin", "reception", "technician", "warehouse")


MENU = [
    {"label": "Panel", "endpoint": "reports.dashboard", "roles": ALL_ROLES},
    {"label": "Servis Kayıtları", "endpoint": "tickets.list_tickets",
     "roles": ("admin", "reception", "technician")},
    {"label": "Yeni Kayıt", "endpoint": "tickets.new_ticket",
     "roles": ("admin", "reception")},
    {"label": "Pano", "endpoint": "tickets.board",
     "roles": ("admin", "technician")},
    {"label": "Müşteriler", "endpoint": "customers.list_customers",
     "roles": ("admin", "reception", "technician")},
    {"label": "Parça/Stok", "endpoint": "inventory.list_parts",
     "roles": ("admin", "warehouse", "technician")},
    {"label": "Sipariş", "endpoint": "inventory.list_orders",
     "roles": ("admin", "warehouse")},
    {"label": "Faturalar", "endpoint": "billing.list_invoices",
     "roles": ("admin", "reception")},
    {"label": "Bildirimler", "endpoint": "notifications.list_notifications",
     "roles": ("admin", "reception")},
    {"label": "Raporlar", "endpoint": "reports.reports_index",
     "roles": ("admin",)},
    {"label": "Kullanıcılar", "endpoint": "users.list_users",
     "roles": ("admin",)},
]


def has_endpoint(name):
    """True if the endpoint is registered on the current app."""
    return name in current_app.view_functions


def inject_layout():
    """Build sidebar menu items for the logged-in user's role."""
    menu_items = []
    if current_user.is_authenticated:
        role = getattr(current_user, "role", None)
        for item in MENU:
            if role not in item["roles"]:
                continue
            if not has_endpoint(item["endpoint"]):
                continue
            menu_items.append({
                "label": item["label"],
                "endpoint": item["endpoint"],
                "url": url_for(item["endpoint"]),
            })
    return {
        "menu_items": menu_items,
        "has_endpoint": has_endpoint,
        "STATUS_LABELS": STATUS_LABELS,
        "ROLE_LABELS": ROLE_LABELS,
        "VAT_RATE": VAT_RATE,
        "DEVICE_TYPES": DEVICE_TYPES,
        "DEVICE_LABELS": DEVICE_LABELS,
    }
