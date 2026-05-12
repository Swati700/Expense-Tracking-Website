from flask import Blueprint, render_template, request, redirect, url_for, flash, session, Response
from flask_login import login_user, logout_user, login_required, current_user
from flask_mail import Message
from . import db, mail
from .models import Expense, User
from datetime import datetime
import random
import json
import csv
import io

main = Blueprint('main', __name__)

@main.route('/', methods=['GET', 'POST'])
@login_required
def dashboard():
    category_filter = request.args.get('category')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    query = Expense.query.filter_by(user_id=current_user.id)

    if category_filter and category_filter != 'All':
        query = query.filter_by(category=category_filter)
    if start_date:
        s_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(Expense.date_posted >= s_date)
    if end_date:
        e_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(Expense.date_posted <= e_date)

    expenses = query.order_by(Expense.date_posted.desc()).all()
    total_amount = sum(exp.amount for exp in expenses)

    category_totals = {}
    for exp in expenses:
        category_totals[exp.category] = category_totals.get(exp.category, 0) + exp.amount

    chart_data = json.dumps(category_totals)
    return render_template('dashboard.html', expenses=expenses, total=total_amount, chart_data=chart_data)

@main.route('/add', methods=['POST'])
@login_required
def add_expense():
    title = request.form.get('title')
    amount = request.form.get('amount')
    category = request.form.get('category')
    custom_category = request.form.get('custom_category')
    date_str = request.form.get('date')

    if category == 'Other' and custom_category:
        category = custom_category.strip()

    if title and amount and date_str:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        new_expense = Expense(title=title, amount=float(amount), category=category, date_posted=date_obj, author=current_user)
        db.session.add(new_expense)
        db.session.commit()
    
    return redirect(url_for('main.dashboard'))

# --- NEW EDIT FEATURE ---
@main.route('/edit/<int:id>', methods=['POST'])
@login_required
def edit_expense(id):
    expense = Expense.query.get_or_404(id)
    
    # Ensure the user owns this record
    if expense.author != current_user:
        return redirect(url_for('main.dashboard'))
        
    expense.title = request.form.get('title')
    expense.amount = float(request.form.get('amount'))
    
    category = request.form.get('category')
    custom_category = request.form.get('custom_category')
    if category == 'Other' and custom_category:
        expense.category = custom_category.strip()
    else:
        expense.category = category
        
    date_str = request.form.get('date')
    expense.date_posted = datetime.strptime(date_str, '%Y-%m-%d').date()
    
    db.session.commit()
    flash('Transaction successfully updated!', 'success')
    return redirect(url_for('main.dashboard'))

@main.route('/delete/<int:id>')
@login_required
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    if expense.author == current_user:
        db.session.delete(expense)
        db.session.commit()
    return redirect(url_for('main.dashboard'))

@main.route('/export')
@login_required
def export_csv():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date_posted.desc()).all()
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Date', 'Description', 'Category', 'Amount (INR)'])
    for exp in expenses: cw.writerow([exp.date_posted, exp.title, exp.category, exp.amount])
    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers["Content-Disposition"] = f"attachment; filename=Expense_Report_{datetime.now().strftime('%Y-%m-%d')}.csv"
    return output

# --- AUTHENTICATION ---
@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        if password != request.form.get('confirm_password'):
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('main.register'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('main.register'))
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email')).first()
        if user and user.check_password(request.form.get('password')):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        flash('Login failed. Check email and password.', 'danger')
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))

@main.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        if user:
            otp = str(random.randint(100000, 999999))
            user.otp_secret = otp
            db.session.commit()
            session['reset_email'] = email
            print(f"------------\nOTP for {email}: {otp}\n------------")
            try:
                msg = Message('Password Reset OTP', sender='noreply@expenseapp.com', recipients=[email])
                msg.body = f'Your OTP is: {otp}'
                mail.send(msg)
            except:
                flash(f'Email failed. Testing Mode OTP: {otp}', 'info')
            return redirect(url_for('main.verify_otp'))
        flash('Email not found.', 'danger')
    return render_template('forgot_password.html')

@main.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp():
    if 'reset_email' not in session: return redirect(url_for('main.login'))
    if request.method == 'POST':
        user = User.query.filter_by(email=session['reset_email']).first()
        if user and user.otp_secret == request.form.get('otp'): return redirect(url_for('main.reset_password'))
        flash('Invalid OTP.', 'danger')
    return render_template('verify_otp.html')

@main.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_email' not in session: return redirect(url_for('main.login'))
    if request.method == 'POST':
        password = request.form.get('password')
        if password != request.form.get('confirm_password'):
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('main.reset_password'))
        user = User.query.filter_by(email=session['reset_email']).first()
        user.set_password(password)
        user.otp_secret = None
        db.session.commit()
        session.pop('reset_email', None)
        flash('Password reset successful. Please login.', 'success')
        return redirect(url_for('main.login'))
    return render_template('reset_password.html')