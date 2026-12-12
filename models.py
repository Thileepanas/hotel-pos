from datetime import datetime, timedelta
from flask import current_app
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='cashier')
    is_active = db.Column(db.Boolean, default=True)
    otp_hash = db.Column(db.String(255))
    otp_expiry = db.Column(db.DateTime)
    otp_attempts = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def set_password(self, pwd):
        self.password_hash = generate_password_hash(pwd)

    def check_password(self, pwd):
        return check_password_hash(self.password_hash, pwd)

    def generate_otp(self):
        import secrets
        otp = f'{secrets.randbelow(1000000):06d}'
        self.otp_hash = generate_password_hash(otp)
        self.otp_expiry = datetime.now() + timedelta(minutes=current_app.config['OTP_EXPIRY_MINUTES'])
        self.otp_attempts = 0
        return otp

    def verify_otp(self, otp):
        if not self.otp_hash or not self.otp_expiry:
            return False
        if datetime.now() > self.otp_expiry:
            return False
        if (self.otp_attempts or 0) >= current_app.config['OTP_MAX_ATTEMPTS']:
            return False
        if check_password_hash(self.otp_hash, otp):
            self.otp_hash = None
            self.otp_expiry = None
            self.otp_attempts = 0
            return True
        self.otp_attempts = (self.otp_attempts or 0) + 1
        return False

    def has_role(self, *roles):
        return self.role in roles


@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))


class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), nullable=False, default='Main')
    price = db.Column(db.Float, nullable=False, default=0.0)
    description = db.Column(db.Text)
    is_available = db.Column(db.Boolean, default=True)
    shortcut = db.Column(db.String(10), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    recipes = db.relationship('Recipe', backref='menu_item', cascade='all, delete-orphan')


class Ingredient(db.Model):
    __tablename__ = 'ingredients'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    unit = db.Column(db.String(20), default='kg')
    quantity = db.Column(db.Float, default=0.0)
    low_stock_threshold = db.Column(db.Float, default=5.0)
    cost_per_unit = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Recipe(db.Model):
    __tablename__ = 'recipes'
    id = db.Column(db.Integer, primary_key=True)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    ingredient_id = db.Column(db.Integer, db.ForeignKey('ingredients.id'), nullable=False)
    quantity_used = db.Column(db.Float, default=0.0)

    ingredient = db.relationship('Ingredient')


class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(20), unique=True)
    table_number = db.Column(db.String(20))
    notes = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, preparing, ready, served, completed, cancelled
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.now)

    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')
    creator = db.relationship('User')
    bill = db.relationship('Bill', backref='order', uselist=False, cascade='all, delete-orphan')

    @property
    def total(self):
        return sum(i.subtotal for i in self.items)


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float, default=0.0)
    subtotal = db.Column(db.Float, default=0.0)

    menu_item = db.relationship('MenuItem')


class Bill(db.Model):
    __tablename__ = 'bills'
    id = db.Column(db.Integer, primary_key=True)
    bill_number = db.Column(db.String(30), unique=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    subtotal = db.Column(db.Float, default=0.0)
    tax = db.Column(db.Float, default=0.0)
    discount = db.Column(db.Float, default=0.0)
    total = db.Column(db.Float, default=0.0)
    payment_mode = db.Column(db.String(20), default='cash')
    cashier_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    paid_at = db.Column(db.DateTime, default=datetime.now)

    cashier = db.relationship('User')