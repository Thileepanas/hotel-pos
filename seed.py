from app import create_app
from extensions import db
from models import User, MenuItem, Ingredient, Recipe


def seed():
    app = create_app()
    with app.app_context():
        if User.query.first():
            print('Data already exists. Skipping.')
            return

        users = [
            ('Admin', 'admin@hotel.com', 'admin123', 'admin'),
            ('Manager', 'manager@hotel.com', 'manager123', 'manager'),
            ('Cashier', 'cashier@hotel.com', 'cashier123', 'cashier'),
            ('Kitchen', 'kitchen@hotel.com', 'kitchen123', 'kitchen'),
        ]
        for name, email, pwd, role in users:
            u = User(name=name, email=email, role=role)
            u.set_password(pwd)
            db.session.add(u)

        ings = [
            Ingredient(name='Rice', unit='kg', quantity=50, low_stock_threshold=10, cost_per_unit=60),
            Ingredient(name='Chicken', unit='kg', quantity=20, low_stock_threshold=5, cost_per_unit=200),
            Ingredient(name='Oil', unit='L', quantity=15, low_stock_threshold=5, cost_per_unit=150),
            Ingredient(name='Onion', unit='kg', quantity=25, low_stock_threshold=8, cost_per_unit=30),
            Ingredient(name='Tomato', unit='kg', quantity=15, low_stock_threshold=5, cost_per_unit=40),
        ]
        db.session.add_all(ings)
        db.session.flush()

        menu = [
            MenuItem(name='Chicken Biryani', category='Main', price=180),
            MenuItem(name='Veg Fried Rice', category='Main', price=120),
            MenuItem(name='Masala Dosa', category='Breakfast', price=80),
            MenuItem(name='Filter Coffee', category='Beverage', price=30),
            MenuItem(name='Tea', category='Beverage', price=20),
        ]
        db.session.add_all(menu)
        db.session.flush()

        db.session.add_all([
            Recipe(menu_item_id=menu[0].id, ingredient_id=ings[0].id, quantity_used=0.5),
            Recipe(menu_item_id=menu[0].id, ingredient_id=ings[1].id, quantity_used=0.3),
            Recipe(menu_item_id=menu[1].id, ingredient_id=ings[0].id, quantity_used=0.4),
        ])
        db.session.commit()
        print('Seed done.')
        for name, email, pwd, role in users:
            print(f'{role}: {email} / {pwd}')


if __name__ == '__main__':
    seed()