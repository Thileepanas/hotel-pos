from flask import (Blueprint, render_template, redirect, url_for,
                   flash, session, current_app)
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from extensions import db
from models import User

auth_bp = Blueprint('auth', __name__)


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class OTPForm(FlaskForm):
    otp = StringField('OTP', validators=[DataRequired(), Length(min=6, max=6)])
    submit = SubmitField('Verify')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user and user.is_active and user.check_password(form.password.data):
            if current_app.config['OTP_ENABLED']:
                otp = user.generate_otp()
                db.session.commit()
                print(f'\n>>> OTP for {user.email}: {otp}\n')
                session['pending_user_id'] = user.id
                session['dev_otp'] = otp
                flash('OTP sent. In dev mode check console.', 'info')
                return redirect(url_for('auth.otp_verify'))
            login_user(user)
            flash(f'Welcome {user.name}!', 'success')
            return redirect(url_for('main.dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html', form=form)


@auth_bp.route('/otp', methods=['GET', 'POST'])
def otp_verify():
    pending_id = session.get('pending_user_id')
    if not pending_id:
        return redirect(url_for('auth.login'))
    user = User.query.get(pending_id)
    if not user:
        session.pop('pending_user_id', None)
        return redirect(url_for('auth.login'))
    form = OTPForm()
    if form.validate_on_submit():
        if user.verify_otp(form.otp.data.strip()):
            db.session.commit()
            login_user(user)
            session.pop('pending_user_id', None)
            flash(f'Welcome {user.name}!', 'success')
            return redirect(url_for('main.dashboard'))
        db.session.commit()
        flash('Invalid or expired OTP.', 'danger')
    return render_template('auth/otp.html', form=form)


@auth_bp.route('/resend-otp')
def resend_otp():
    pending_id = session.get('pending_user_id')
    if not pending_id:
        return redirect(url_for('auth.login'))
    user = User.query.get(pending_id)
    if user:
        otp = user.generate_otp()
        db.session.commit()
        print(f'\n>>> OTP for {user.email}: {otp}\n', flush=True)
        session['dev_otp'] = otp 
        flash('New OTP sent. Check the yellow box.', 'info')
    return redirect(url_for('auth.otp_verify'))


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('auth.login'))