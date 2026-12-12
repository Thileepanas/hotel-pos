from functools import wraps
from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from datetime import datetime
from sqlalchemy import func
from extensions import db
from models import Order, MenuItem, Ingredient, Bill

main_bp = Blueprint('main', __name__)


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapped
    return decorator


@main_bp.route('/')
@login_required
def dashboard():
    today = datetime.now().date()
    start = datetime.combine(today, datetime.min.time())
    end = datetime.combine(today, datetime.max.time())

    stats = {
        'today_orders': Order.query.filter(Order.created_at.between(start, end)).count(),
        'today_sales': db.session.query(func.coalesce(func.sum(Bill.total), 0))
                        .filter(Bill.paid_at.between(start, end)).scalar() or 0,
        'active_orders': Order.query.filter(Order.status.in_(['pending', 'preparing', 'ready'])).count(),
        'menu_items': MenuItem.query.filter_by(is_available=True).count(),
        'low_stock': Ingredient.query.filter(Ingredient.quantity <= Ingredient.low_stock_threshold).count(),
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()
    return render_template('dashboard.html', stats=stats, recent_orders=recent_orders)