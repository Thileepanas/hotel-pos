from flask import Flask
from flask_login import current_user
from config import Config
from extensions import db, login_manager, csrf
import models  # noqa


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.menu import menu_bp
    from routes.inventory import inventory_bp
    from routes.orders import orders_bp
    from routes.billing import billing_bp
    from routes.reports import reports_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_globals():
        return dict(
            HOTEL_NAME=app.config['HOTEL_NAME'],
            HOTEL_ADDRESS=app.config['HOTEL_ADDRESS'],
            HOTEL_PHONE=app.config['HOTEL_PHONE'],
            HOTEL_GSTIN=app.config['HOTEL_GSTIN'],
            TAX_PERCENT=app.config['TAX_PERCENT'],
        )

    @app.template_filter('currency')
    def currency_filter(v):
        try:
            return f'₹{float(v):,.2f}'
        except (TypeError, ValueError):
            return '₹0.00'

    with app.app_context():
        db.create_all()
        
        # Auto Seed Logic (For Online Demo)
        from models import User
        if not User.query.first():
            try:
                from seed import seed
                seed()
                print("✅ Database auto-seeded successfully!")
            except Exception as e:
                print(f"❌ Seeding error: {e}")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
else:
    app = create_app()