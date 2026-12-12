from flask import Blueprint, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from extensions import db
from models import User
from routes.main import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


class UserForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone')
    role = SelectField('Role', choices=[
        ('admin', 'Admin'), ('manager', 'Manager'),
        ('cashier', 'Cashier'), ('kitchen', 'Kitchen')
    ])
    password = PasswordField('Password (leave blank to keep current)')
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save')


@admin_bp.route('/users')
@role_required('admin')
def users():
    return render_template('admin/users.html', users=User.query.order_by(User.name).all())


@admin_bp.route('/users/new', methods=['GET', 'POST'])
@role_required('admin')
def new_user():
    form = UserForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data.lower()).first():
            flash('Email already exists.', 'danger')
        elif not form.password.data or len(form.password.data) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        else:
            u = User(
                name=form.name.data, email=form.email.data.lower(),
                phone=form.phone.data, role=form.role.data, is_active=form.is_active.data
            )
            u.set_password(form.password.data)
            db.session.add(u)
            db.session.commit()
            flash('User created.', 'success')
            return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', form=form, title='New User')


@admin_bp.route('/users/<int:uid>/edit', methods=['GET', 'POST'])
@role_required('admin')
def edit_user(uid):
    u = User.query.get_or_404(uid)
    form = UserForm(obj=u)
    if form.validate_on_submit():
        u.name = form.name.data
        u.email = form.email.data.lower()
        u.phone = form.phone.data
        u.role = form.role.data
        u.is_active = form.is_active.data
        if form.password.data:
            u.set_password(form.password.data)
        db.session.commit()
        flash('User updated.', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', form=form, title='Edit User')


@admin_bp.route('/users/<int:uid>/delete', methods=['POST'])
@role_required('admin')
def delete_user(uid):
    u = User.query.get_or_404(uid)
    db.session.delete(u)
    db.session.commit()
    flash('User deleted.', 'info')
    return redirect(url_for('admin.users'))