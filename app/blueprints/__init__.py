def register_blueprints(app):
    from app.blueprints.main import bp as main_bp
    app.register_blueprint(main_bp)
    from app.blueprints.auth import bp as auth_bp
    app.register_blueprint(auth_bp)
    from app.blueprints.users import bp as users_bp
    app.register_blueprint(users_bp)
    from app.blueprints.customers import bp as customers_bp
    app.register_blueprint(customers_bp)
    from app.blueprints.devices import bp as devices_bp
    app.register_blueprint(devices_bp)
    from app.blueprints.tickets import bp as tickets_bp
    app.register_blueprint(tickets_bp)
    from app.blueprints.repair import bp as repair_bp
    app.register_blueprint(repair_bp)
    from app.blueprints.inventory import bp as inventory_bp
    app.register_blueprint(inventory_bp)
    from app.blueprints.notifications import bp as notifications_bp
    app.register_blueprint(notifications_bp)
    from app.blueprints.billing import bp as billing_bp
    app.register_blueprint(billing_bp)
    from app.blueprints.reports import bp as reports_bp
    app.register_blueprint(reports_bp)
    from app.blueprints.public import bp as public_bp
    app.register_blueprint(public_bp)
    return None  # <<BP>>
