from importlib import import_module

BLUEPRINTS = (
    "main",
    "auth",
    "users",
    "customers",
    "devices",
    "tickets",
    "repair",
    "inventory",
    "notifications",
    "billing",
    "reports",
    "public",
)


def register_blueprints(app):
    """Her paketin `bp` nesnesini uygulamaya kaydeder."""
    for name in BLUEPRINTS:
        app.register_blueprint(import_module(f"app.blueprints.{name}").bp)
