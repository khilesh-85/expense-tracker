from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from datetime import datetime
from app.models import Transaction
from app import db

main = Blueprint("main", __name__)

@main.route("/")
def home():
    return render_template("home.html")

@main.route("/dashboard")
@login_required
def dashboard():
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()

    total_income = sum(t.amount for t in transactions if t.type == "income")
    total_expense = sum(t.amount for t in transactions if t.type == "expense")
    balance = total_income - total_expense

    # Category-wise expense
    category_data = {}
    for t in transactions:
        if t.type == "expense":
            category_data[t.category] = category_data.get(t.category, 0) + t.amount

    return render_template(
        "dashboard.html",
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        categories=list(category_data.keys()),
        amounts=list(category_data.values())
    )


@main.route("/add", methods=["POST"])
@login_required
def add_transaction():
    amount = float(request.form.get("amount"))
    category = request.form.get("category")
    txn_type = request.form.get("type")
    date = datetime.strptime(request.form.get("date"), "%Y-%m-%d").date()

    transaction = Transaction(
        amount=amount,
        category=category,
        type=txn_type,
        date=date,
        user_id=current_user.id
    )

    db.session.add(transaction)
    db.session.commit()

    return redirect(url_for("main.dashboard"))
@main.route("/delete/<int:id>")
@login_required
def delete_transaction(id):
    transaction = Transaction.query.get_or_404(id)

    if transaction.user_id != current_user.id:
        return redirect(url_for("main.dashboard"))

    db.session.delete(transaction)
    db.session.commit()
    return redirect(url_for("main.dashboard"))
@main.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_transaction(id):
    t = Transaction.query.get_or_404(id)

    if t.user_id != current_user.id:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        t.amount = request.form.get("amount")
        t.category = request.form.get("category")
        t.type = request.form.get("type")
        t.date = datetime.strptime(request.form.get("date"), "%Y-%m-%d").date()

        db.session.commit()
        return redirect(url_for("main.dashboard"))

    return render_template("edit.html", t=t)
