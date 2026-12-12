from flask import Blueprint, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SubmitField
from wtforms.validators import DataRequired, NumberRange
from extensions import db
from models import Ingredient
from routes.main import role_required

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory')


class IngredientForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    unit = StringField('Unit', validators=[DataRequired()])
    quantity = FloatField('Quantity', validators=[DataRequired(), NumberRange(min=0)])
    low_stock_threshold = FloatField('Low Stock Threshold', validators=[DataRequired(), NumberRange(min=0)])
    cost_per_unit = FloatField('Cost / Unit', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Save')


@inventory_bp.route('/')
@role_required('admin', 'manager')
def list_items():
    items = Ingredient.query.order_by(Ingredient.name).all()
    return render_template('inventory/list.html', items=items)


@inventory_bp.route('/new', methods=['GET', 'POST'])
@role_required('admin', 'manager')
def new_item():
    form = IngredientForm()
    if form.validate_on_submit():
        db.session.add(Ingredient(**{f: getattr(form, f).data for f in
                                     ['name', 'unit', 'quantity', 'low_stock_threshold', 'cost_per_unit']}))
        db.session.commit()
        flash('Ingredient added.', 'success')
        return redirect(url_for('inventory.list_items'))
    return render_template('inventory/form.html', form=form, title='New Ingredient')


@inventory_bp.route('/<int:item_id>/edit', methods=['GET', 'POST'])
@role_required('admin', 'manager')
def edit_item(item_id):
    item = Ingredient.query.get_or_404(item_id)
    form = IngredientForm(obj=item)
    if form.validate_on_submit():
        item.name = form.name.data
        item.unit = form.unit.data
        item.quantity = form.quantity.data
        item.low_stock_threshold = form.low_stock_threshold.data
        item.cost_per_unit = form.cost_per_unit.data
        db.session.commit()
        flash('Ingredient updated.', 'success')
        return redirect(url_for('inventory.list_items'))
    return render_template('inventory/form.html', form=form, title='Edit Ingredient')


@inventory_bp.route('/<int:item_id>/delete', methods=['POST'])
@role_required('admin', 'manager')
def delete_item(item_id):
    db.session.delete(Ingredient.query.get_or_404(item_id))
    db.session.commit()
    flash('Ingredient deleted.', 'info')
    return redirect(url_for('inventory.list_items'))