
from django.contrib.auth.decorators import login_required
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
            "Your expenses have used up your income. "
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
            "savings target and reviewing it regularly."
        )

    else:
        return (
            f"You're currently retaining {savings_percentage:.1f}% "
            "of your income. Start small: review optional expenses "
            "and choose an affordable savings target."
        )


# Dashboard
@login_required
def home(request):

    today = timezone.localdate()

    # Only fetch the logged-in user's transactions
    user_transactions = Expense.objects.filter(user=request.user)

    # Total Accumulated Savings Across All Salary Cycles
    all_transactions = user_transactions.filter(
        date__lte=today
    )

    total_income_all_time = all_transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_expenses_all_time = all_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_savings = (
        total_income_all_time - total_expenses_all_time
    )

    # Find the latest salary received
    current_salary = user_transactions.filter(
        transaction_type='Income',
        category='Salary',
        date__lte=today
    ).order_by('-date', '-id').first()

    if current_salary:

        # Current salary cycle
        cycle_start = current_salary.date
        cycle_end = current_salary.next_salary_date

        if cycle_end:
            cycle_transactions = user_transactions.filter(
                date__gte=cycle_start,
                date__lt=cycle_end
            )
        else:
            cycle_transactions = user_transactions.filter(
                date__gte=cycle_start,
                date__lte=today
            )

        # Find the previous salary
        previous_salary = user_transactions.filter(
            transaction_type='Income',
            category='Salary',
            date__lt=cycle_start
        ).order_by('-date', '-id').first()

        if previous_salary:
            previous_month_transactions = user_transactions.filter(
                date__gte=previous_salary.date,
                date__lt=cycle_start
            )
        else:
            previous_month_transactions = user_transactions.none()

        cycle_active = (
            cycle_end is None or today < cycle_end
        )

    else:
        # Until the first salary is recorded, temporarily
        # show calendar-month transactions.
        cycle_start = None
        cycle_end = None
        cycle_active = False

        cycle_transactions = user_transactions.filter(
            date__year=today.year,
            date__month=today.month
        )

        from datetime import timedelta

        first_day_this_month = today.replace(day=1)

        last_day_previous_month = (
            first_day_this_month - timedelta(days=1)
        )

        previous_month_transactions = user_transactions.filter(
            date__year=last_day_previous_month.year,
            date__month=last_day_previous_month.month
        )

    # Transactions in the current cycle
    expenses = cycle_transactions.order_by('-date', '-id')

    # Salary income
    salary = cycle_transactions.filter(
        transaction_type='Income'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Bonus income
    bonus_money = cycle_transactions.filter(
        transaction_type='Bonus'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Total money received
    total_income = salary + bonus_money

    # Total expenses
    total_expenses = cycle_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Remaining balance in current cycle
    balance = total_income - total_expenses

    # Previous cycle calculations
    previous_income = previous_month_transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or 0

    previous_expenses = previous_month_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    previous_balance = previous_income - previous_expenses

    # Savings projections
    projected_savings_3 = balance * 3
    projected_savings_6 = balance * 6
    projected_savings_12 = balance * 12

    # Compare expenses with previous cycle
    expense_change = total_expenses - previous_expenses

    if previous_expenses > 0:
        expense_change_percent = (
            expense_change / previous_expenses
        ) * 100
    else:
        expense_change_percent = None

    # Spending breakdown by category
    category_totals = cycle_transactions.filter(
        transaction_type='Expense'
    ).values('category').annotate(
        total=Sum('amount')
    ).order_by('-total')

    category_totals = list(category_totals)

    for category in category_totals:

        category['category_display'] = (
            category['category'].title()
        )

        if total_expenses > 0:
            category['percentage'] = round(
                (category['total'] / total_expenses) * 100,
                1
            )
        else:
            category['percentage'] = 0

    # Dashboard progress message
    if not current_salary:

        progress_message = (
            "Your money journey starts here. "
            "Add your salary details to begin tracking "
            "your salary cycle."
        )

    elif total_income <= 0:

        progress_message = (
            "Add your income to see your financial progress."
        )

    elif balance < 0:

        progress_message = (
            "Your spending is currently higher than your income. "
            "Let's find a few manageable ways to reduce expenses."
        )

    else:

        retained_percentage = (balance / total_income) * 100

        progress_message = (
            f"You've retained {retained_percentage:.1f}% "
            "of the money you've received in this salary cycle. "
            "Every little step counts!"
        )

    # Personalized savings suggestion
    savings_suggestion = generate_savings_suggestion(
        total_income,
        total_expenses,
        balance
    )

    # Dashboard context
    context = {
        'expenses': expenses,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'category_totals': category_totals,
        'savings_suggestion': savings_suggestion,
        'progress_message': progress_message,
        'previous_income': previous_income,
        'previous_expenses': previous_expenses,
        'previous_balance': previous_balance,
        'expense_change': expense_change,
        'expense_change_percent': expense_change_percent,
        'projected_savings_3': projected_savings_3,
        'projected_savings_6': projected_savings_6,
        'projected_savings_12': projected_savings_12,
        'salary': salary,
        'bonus_money': bonus_money,
        'cycle_start': cycle_start,
        'cycle_end': cycle_end,
        'cycle_active': cycle_active,

        # Total accumulated savings
        'total_savings': total_savings,
    }

    return render(request, 'home.html', context)


# Transactions page
@login_required
def transactions(request):

    income_form = IncomeForm()
    bonus_form = BonusForm()
    expense_form = ExpenseForm()

    if request.method == 'POST':

        form_type = request.POST.get('form_type')

        if form_type == 'income':
            income_form = IncomeForm(request.POST)

            if income_form.is_valid():
                income = income_form.save(commit=False)
                income.user = request.user
                income.save()
                return redirect('transactions')

        elif form_type == 'bonus':
            bonus_form = BonusForm(request.POST)

            if bonus_form.is_valid():
                bonus = bonus_form.save(commit=False)
                bonus.user = request.user
                bonus.save()
                return redirect('transactions')

        elif form_type == 'expense':
            expense_form = ExpenseForm(request.POST)

            if expense_form.is_valid():
                expense = expense_form.save(commit=False)
                expense.user = request.user
                expense.save()
                return redirect('transactions')

    expenses = Expense.objects.filter(
        user=request.user
    ).order_by('-date', '-id')

    context = {
        'income_form': income_form,
        'bonus_form': bonus_form,
        'expense_form': expense_form,
        'expenses': expenses,
    }

    return render(request, 'transactions.html', context)


# Delete transaction
@login_required
def delete_transaction(request, expense_id):

    if request.method == 'POST':

        expense = get_object_or_404(
            Expense,
            id=expense_id,
            user=request.user
        )

        expense.delete()

    return redirect('transactions')


# Edit transaction
@login_required
def edit_transaction(request, expense_id):

    expense = get_object_or_404(
        Expense,
        id=expense_id,
        user=request.user
    )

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

# Savings History Page
@login_required
def savings_history(request):

    user_transactions = Expense.objects.filter(
        user=request.user
    ).order_by('date', 'id')

    salary_transactions = user_transactions.filter(
        transaction_type='Income',
        category='Salary',
        date__lte=timezone.localdate()
    )

    history = []

    for salary in salary_transactions:

        cycle_start = salary.date
        cycle_end = salary.next_salary_date

        if cycle_end:
            cycle_transactions = user_transactions.filter(
                date__gte=cycle_start,
                date__lt=cycle_end
            )
        else:
            cycle_transactions = user_transactions.filter(
                date__gte=cycle_start,
                date__lte=timezone.localdate()
            )

        income = cycle_transactions.filter(
            transaction_type__in=['Income', 'Bonus']
        ).aggregate(total=Sum('amount'))['total'] or 0

        expenses = cycle_transactions.filter(
            transaction_type='Expense'
        ).aggregate(total=Sum('amount'))['total'] or 0

        savings = income - expenses

        history.append({
            'salary_date': cycle_start,
            'next_salary_date': cycle_end,
            'income': income,
            'expenses': expenses,
            'savings': savings,
        })

    context = {
        'history': history,
    }

    return render(request, 'savings_history.html', context)
