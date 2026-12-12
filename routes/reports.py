from datetime import datetime
from flask import Blueprint, render_template, request
from models import Bill, OrderItem
from routes.main import role_required

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/sales')
@role_required('admin', 'manager')
def sales():
    today = datetime.now().date().isoformat()
    start = request.args.get('start', today)
    end = request.args.get('end', today)
    start_dt = datetime.strptime(start, '%Y-%m-%d')
    end_dt = datetime.combine(datetime.strptime(end, '%Y-%m-%d').date(), datetime.max.time())

    bills = Bill.query.filter(Bill.paid_at.between(start_dt, end_dt)) \
                      .order_by(Bill.paid_at.desc()).all()

    total_sales = sum(b.total for b in bills)
    total_tax = sum(b.tax for b in bills)

    by_mode = {}
    for b in bills:
        by_mode[b.payment_mode] = by_mode.get(b.payment_mode, 0) + b.total

    item_sales = {}
    order_ids = [b.order_id for b in bills]
    if order_ids:
        for oi in OrderItem.query.filter(OrderItem.order_id.in_(order_ids)).all():
            name = oi.menu_item.name if oi.menu_item else 'Deleted Item'
            e = item_sales.setdefault(name, {'qty': 0, 'amount': 0.0})
            e['qty'] += oi.quantity
            e['amount'] += oi.subtotal

    item_sales = sorted(item_sales.items(), key=lambda x: x[1]['amount'], reverse=True)

    return render_template('reports/sales.html', bills=bills, start=start, end=end,
                           total_sales=total_sales, total_tax=total_tax,
                           by_mode=by_mode, item_sales=item_sales)