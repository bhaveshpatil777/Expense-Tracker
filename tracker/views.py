from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum
from .models import Transaction


# ------------------ SIGNUP ------------------

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)   # Auto login after signup
            return redirect('profile')
    else:
        form = UserCreationForm()

    return render(request, 'signup.html', {'form': form})


# ------------------ DASHBOARD ------------------

@login_required
def dashboard(request):
    transactions = Transaction.objects.filter(user=request.user)

    # ---- Calculations ----
    income = transactions.filter(category="Income").aggregate(
        Sum("amount")
    )["amount__sum"] or 0

    savings = transactions.filter(category="Savings").aggregate(
        Sum("amount")
    )["amount__sum"] or 0

    investment = transactions.filter(category="Investment").aggregate(
        Sum("amount")
    )["amount__sum"] or 0

    expenses = transactions.exclude(
        category__in=["Income", "Savings", "Investment"]
    ).aggregate(
        Sum("amount")
    )["amount__sum"] or 0

    # ---- Balance Logic ----
    balance = income - (expenses + savings + investment)

    error = None

    # ---- Add Transaction ----
    if request.method == "POST":
        title = request.POST.get("title")
        amount = float(request.POST.get("amount"))
        category = request.POST.get("category")

        # Prevent over-budget transactions
        if category != "Income" and amount > balance:
            error = "INSUFFICIENT BALANCE REMAINING"
        else:
            Transaction.objects.create(
                user=request.user,
                title=title,
                amount=amount,
                category=category
            )
            return redirect("dashboard")

    return render(request, "dashboard.html", {
        "transactions": transactions,
        "income": income,
        "expenses": expenses,
        "savings": savings,
        "investment": investment,
        "balance": balance,
        "error": error
    })


# ------------------ PROFILE ------------------

@login_required
def profile(request):
    return render(request, "profile.html")


# ------------------ CONTACT ------------------

@login_required
def contact(request):
    return render(request, "contactus.html")


# ------------------ FAQ ------------------

@login_required
def faq(request):
    return render(request, "faq.html")


# ------------------ DELETE ------------------

@login_required
def delete_transaction(request, id):
    transaction = get_object_or_404(Transaction, id=id, user=request.user)
    transaction.delete()
    return redirect('dashboard')


# ------------------ EDIT (UPDATE) ------------------

@login_required
def edit_transaction(request, id):
    t = get_object_or_404(Transaction, id=id, user=request.user)

    if request.method == "POST":
        t.title = request.POST.get("title")
        t.amount = request.POST.get("amount")
        t.category = request.POST.get("category")
        t.save()
        return redirect('dashboard')

    return render(request, "edit.html", {"t": t})
