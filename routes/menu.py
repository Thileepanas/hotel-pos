from flask import Blueprint, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import (StringField, FloatField, TextAreaField,
                     BooleanField, SubmitField, SelectField)
from wtforms.validators import DataRequired, Length, NumberRange
from extensions import db
from models import MenuItem
from routes.main import role_required

menu_bp = Blueprint('menu', __name__, url_prefix='/menu')


class MenuForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=120)])
    category = SelectField('Category', choices=[
        ('Breakfast', 'Breakfast'), ('Main', 'Main'),
        ('Snacks', 'Snacks'), ('Beverage', 'Beverage'), ('Dessert', 'Dessert')
    ])
    price = FloatField('Price', validators=[DataRequired(), NumberRange(min=0)])
    description = TextAreaField('Description')
    is_available = BooleanField('Available', default=True)
    submit = SubmitField('Save')
    shortcut = StringField('Shortcut Code', validators=[Length(max=10)])
    submit = SubmitField('Save')


@menu_bp.route('/')
@role_required('admin', 'manager')
def list_items():
    items = MenuItem.query.order_by(MenuItem.category, MenuItem.name).all()
    return render_template('menu/list.html', items=items)


@menu_bp.route('/new', methods=['GET', 'POST'])
@role_required('admin', 'manager')
def new_item():
    form = MenuForm()
    if form.validate_on_submit():
        db.session.add(MenuItem(
            name=form.name.data.strip(),
            category=form.category.data,
            price=form.price.data,
            description=form.description.data,
            is_available=form.is_available.data,
            shortcut=form.shortcut.data.lower().strip() if form.shortcut.data else None,
        ))
        db.session.commit()
        flash('Menu item created.', 'success')
        return redirect(url_for('menu.list_items'))
    return render_template('menu/form.html', form=form, title='New Menu Item')


@menu_bp.route('/<int:item_id>/edit', methods=['GET', 'POST'])
@role_required('admin', 'manager')
def edit_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    form = MenuForm(obj=item)
    if form.validate_on_submit():
        item.name = form.name.data.strip()
        item.category = form.category.data
        item.price = form.price.data
        item.description = form.description.data
        item.is_available = form.is_available.data
        item.shortcut = form.shortcut.data.lower().strip() if form.shortcut.data else None
        db.session.commit()
        flash('Menu updated.', 'success')
        return redirect(url_for('menu.list_items'))
    return render_template('menu/form.html', form=form, title='Edit Menu Item')


@menu_bp.route('/<int:item_id>/delete', methods=['POST'])
@role_required('admin', 'manager')
def delete_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash('Menu item deleted.', 'info')
    return redirect(url_for('menu.list_items'))