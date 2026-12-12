from datetime import datetime
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, current_app)
from flask_login import current_user
from extensions import db
from models import Order, Bill
from routes.main import role_required

billing_bp = Blueprint('billing', __name__, url_prefix='/billing')


@billing_bp.route('/')
@role_required('admin', 'manager', 'cashier')
def list_bills():
    bills = Bill.query.order_by(Bill.paid_at.desc()).limit(100).all()
    return render_template('billing/list.html', bills=bills)


@billing_bp.route('/order/<int:order_id>/create', methods=['GET', 'POST'])
@role_required('admin', 'manager', 'cashier')
def create_bill(order_id):
    order = Order.query.get_or_404(order_id)
    if order.bill:
        return redirect(url_for('billing.print_bill', bill_id=order.bill.id))
    if order.status == 'cancelled':
        flash('Cannot bill a cancelled order.', 'danger')
        return redirect(url_for('orders.detail', order_id=order.id))

    subtotal = round(sum(i.subtotal for i in order.items), 2)
    tax = round(subtotal * current_app.config['TAX_PERCENT'] / 100, 2)
    total = round(subtotal + tax, 2)

    if request.method == 'POST':
        bill = Bill(
            bill_number=f'BILL-{order.id:05d}',
            order_id=order.id,
            subtotal=subtotal,
            tax=tax,
            discount=0,
            total=total,
            payment_mode=request.form.get('payment_mode', 'cash'),
            cashier_id=current_user.id,
            paid_at=datetime.now(),
        )
        db.session.add(bill)
        order.status = 'completed'
        db.session.commit()
        flash('Bill generated.', 'success')
        return redirect(url_for('billing.print_bill', bill_id=bill.id))

    return render_template('billing/create.html', order=order,
                           subtotal=subtotal, tax=tax, total=total)


@billing_bp.route('/<int:bill_id>/print')
@role_required('admin', 'manager', 'cashier')
def print_bill(bill_id):
    bill = Bill.query.get_or_404(bill_id)
    return render_template('billing/print.html', bill=bill)