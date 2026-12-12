from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import current_user
from extensions import db
from models import MenuItem, Order, OrderItem, Recipe
from routes.main import role_required

orders_bp = Blueprint('orders', __name__, url_prefix='/orders')


@orders_bp.route('/')
@role_required('admin', 'manager', 'cashier', 'kitchen')
def list_orders():
    orders = Order.query.order_by(Order.created_at.desc()).limit(100).all()
    return render_template('orders/list.html', orders=orders)


@orders_bp.route('/new', methods=['GET', 'POST'])
@role_required('admin', 'manager', 'cashier')
def new_order():
    if request.method == 'POST':
        try:
            data = request.get_json() or {}
            cart = data.get('items', [])
            if not cart:
                return jsonify({'ok': False, 'error': 'Cart is empty'}), 400

            order = Order(
                table_number=(data.get('table_number') or '').strip() or None,
                notes=(data.get('notes') or '').strip() or None,
                created_by=current_user.id,
                status='pending',
            )
            db.session.add(order)
            db.session.flush()

            for line in cart:
                menu_item = MenuItem.query.get(int(line['id']))
                if not menu_item:
                    raise ValueError('Invalid menu item')
                qty = int(line['qty'])
                if qty <= 0:
                    continue
                db.session.add(OrderItem(
                    order_id=order.id,
                    menu_item_id=menu_item.id,
                    quantity=qty,
                    unit_price=menu_item.price,
                    subtotal=menu_item.price * qty,
                ))
                # auto-deduct inventory via recipe
                for recipe in menu_item.recipes:
                    ing = recipe.ingredient
                    ing.quantity = max(0.0, (ing.quantity or 0) - recipe.quantity_used * qty)

            order.order_number = f'ORD-{order.id:05d}'
            db.session.commit()
            return jsonify({'ok': True, 'redirect': url_for('orders.detail', order_id=order.id)})
        except Exception as e:
            db.session.rollback()
            return jsonify({'ok': False, 'error': str(e)}), 400

    items = MenuItem.query.filter_by(is_available=True).order_by(MenuItem.category, MenuItem.name).all()
    categories = {}
    for it in items:
        categories.setdefault(it.category, []).append(it)
    return render_template('orders/new.html', categories=categories)


@orders_bp.route('/<int:order_id>')
@role_required('admin', 'manager', 'cashier', 'kitchen')
def detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('orders/detail.html', order=order)


@orders_bp.route('/<int:order_id>/status', methods=['POST'])
@role_required('admin', 'manager', 'cashier', 'kitchen')
def update_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    allowed = {'pending', 'preparing', 'ready', 'served', 'completed', 'cancelled'}
    if new_status in allowed:
        # restore inventory if cancelled
        if new_status == 'cancelled' and order.status != 'cancelled':
            for oi in order.items:
                for recipe in oi.menu_item.recipes:
                    recipe.ingredient.quantity = (recipe.ingredient.quantity or 0) + recipe.quantity_used * oi.quantity
        order.status = new_status
        db.session.commit()
        flash(f'Order status → {new_status}', 'success')
    return redirect(url_for('orders.detail', order_id=order.id))


@orders_bp.route('/kitchen')
@role_required('admin', 'manager', 'kitchen', 'cashier')
def kitchen():
    orders = Order.query.filter(Order.status.in_(['pending', 'preparing', 'ready'])) \
                        .order_by(Order.created_at).all()
    return render_template('orders/kitchen.html', orders=orders)