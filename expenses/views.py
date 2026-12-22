
from datetime import timedelta

from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import Expense
from .forms import IncomeForm, BonusForm, ExpenseForm, TransactionEditForm

# Personalized Savings Recommendation
def generate_savings_suggestion(income, expenses, balance):

    if income <= 0:
        return (
            "Let's get started! Add your monthly income "
            "so we can understand your finances and suggest "
            "a realistic savings plan."
        )

    savings_percentage = (balance / income) * 100

    if balance <= 0:
        return (
            "Your expenses have used up your monthly income. "
            "Review your non-essential spending and look for "
            "small ways to reduce expenses."
        )

    elif savings_percentage >= 30:
        return (
            f"Great progress! You're currently retaining "
            f"{savings_percentage:.1f}% of your income. "
            "Consider setting a portion aside for your "
            "savings goals or emergency fund."
        )

    elif savings_percentage >= 10:
        return (
            f"You're retaining {savings_percentage:.1f}% "
            "of your income. Try setting a small, consistent "
            "savings target and reviewing it each month."
        )

    else:
        return (
            f"You're currently retaining {savings_percentage:.1f}% "
            "of your income. Start small: review optional expenses "
            "and choose an affordable savings target."
        )


# Dashboard
def home(request):

    today = timezone.localdate()

    # Previous month calculation
    first_day_this_month = today.replace(day=1)

    last_day_previous_month = (
        first_day_this_month - timedelta(days=1)
    )

    # Previous month's transactions
    previous_month_transactions = Expense.objects.filter(
        date__year=last_day_previous_month.year,
        date__month=last_day_previous_month.month
    )

    # Previous month's income
    previous_income = previous_month_transactions.filter(
        transaction_type='Income'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Previous month's expenses
    previous_expenses = previous_month_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Previous month's balance
    previous_balance = previous_income - previous_expenses

    # Current month's transactions
    monthly_transactions = Expense.objects.filter(
        date__year=today.year,
        date__month=today.month
    )

    expenses = monthly_transactions.order_by('-date', '-id')

    # Current month's income
    total_income = monthly_transactions.filter(
        transaction_type='Income'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Current month's expenses
    total_expenses = monthly_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Current month's balance
    balance = total_income - total_expenses
    # Savings Projection (without investment returns)
    projected_savings_3 = balance * 3
    projected_savings_6 = balance * 6
    projected_savings_12 = balance * 12
    # Compare current expenses with previous month
    expense_change = total_expenses - previous_expenses

    if previous_expenses > 0:
        expense_change_percent = (
            expense_change / previous_expenses
        ) * 100
    else:
        expense_change_percent = None

    # Spending breakdown by category
    category_totals = monthly_transactions.filter(
        transaction_type='Expense'
    ).values('category').annotate(
        total=Sum('amount')
    ).order_by('-total')

    # Personalized savings suggestion
    savings_suggestion = generate_savings_suggestion(
        total_income,
        total_expenses,
        balance
    )

    context = {
        'expenses': expenses,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'category_totals': category_totals,
        'savings_suggestion': savings_suggestion,
        'previous_income': previous_income,
        'previous_expenses': previous_expenses,
        'previous_balance': previous_balance,
        'expense_change': expense_change,
        'expense_change_percent': expense_change_percent,
        'projected_savings_3': projected_savings_3,
        'projected_savings_6': projected_savings_6,
        'projected_savings_12': projected_savings_12,
    }

    return render(request, 'home.html', context)


# Transactions page

# Transactions page
def transactions(request):

    income_form = IncomeForm()
    bonus_form = BonusForm()
    expense_form = ExpenseForm()

    if request.method == 'POST':

        form_type = request.POST.get('form_type')

        if form_type == 'income':
            income_form = IncomeForm(request.POST)

            if income_form.is_valid():
                income_form.save()
                return redirect('transactions')

        elif form_type == 'bonus':
            bonus_form = BonusForm(request.POST)

            if bonus_form.is_valid():
                bonus_form.save()
                return redirect('transactions')

        elif form_type == 'expense':
            expense_form = ExpenseForm(request.POST)

            if expense_form.is_valid():
                expense_form.save()
                return redirect('transactions')

    expenses = Expense.objects.all().order_by('-date', '-id')

    context = {
        'income_form': income_form,
        'bonus_form': bonus_form,
        'expense_form': expense_form,
        'expenses': expenses,
    }

    return render(request, 'transactions.html', context)



# Delete transaction
def delete_transaction(request, expense_id):

    if request.method == 'POST':
        expense = get_object_or_404(Expense, id=expense_id)
        expense.delete()

    return redirect('transactions')


# Edit transaction
def edit_transaction(request, expense_id):

    expense = get_object_or_404(Expense, id=expense_id)

    if request.method == 'POST':

        form = TransactionEditForm(
            request.POST,
            instance=expense
        )

        if form.is_valid():
            form.save()
            return redirect('transactions')

    else:
        form = TransactionEditForm(instance=expense)

    return render(request, 'edit_transaction.html', {
        'form': form
    })
