
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import (
    Expense,
    SavingsGoal,
    Budget,
    InvestmentProfile
)

from .forms import (
    IncomeForm,
    BonusForm,
    ExpenseForm,
    TransactionEditForm,
    SavingsGoalForm,
    BudgetForm,
    InvestmentProfileForm
)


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

    user_transactions = Expense.objects.filter(user=request.user)

    # Total accumulated savings
    all_transactions = user_transactions.filter(
        date__lte=today
    )

    total_income_all_time = all_transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_expenses_all_time = all_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_savings = total_income_all_time - total_expenses_all_time

    # Find latest salary received
    current_salary = user_transactions.filter(
        transaction_type='Income',
        category='Salary',
        date__lte=today
    ).order_by('-date', '-id').first()

    if current_salary:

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

        # Previous salary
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
        # Temporary calendar-month tracking until first salary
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

    expenses = cycle_transactions.order_by('-date', '-id')

    # Salary income
    salary = cycle_transactions.filter(
        transaction_type='Income'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Bonus income
    bonus_money = cycle_transactions.filter(
        transaction_type='Bonus'
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_income = salary + bonus_money

    # Expenses
    total_expenses = cycle_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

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

    # Spending breakdown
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
        'total_savings': total_savings,
    }

    return render(request, 'home.html', context)

# Transactions page
@login_required
def transactions(request):

    import calendar
    from datetime import date, timedelta

    today = timezone.localdate()

    def add_one_month(input_date):
        next_month = input_date.month + 1
        next_year = input_date.year

        if next_month > 12:
            next_month = 1
            next_year += 1

        last_day = calendar.monthrange(
            next_year,
            next_month
        )[1]

        return date(
            next_year,
            next_month,
            min(input_date.day, last_day)
        )

    # Find the latest salary that has actually been received
    previous_salary = Expense.objects.filter(
        user=request.user,
        transaction_type='Income',
        category='Salary',
        date__lte=today
    ).order_by('-date', '-id').first()

    # Automatically suggest the next received salary date
    if previous_salary:
        suggested_received_date = (
            previous_salary.next_salary_date
            or add_one_month(previous_salary.date)
        )
    else:
        suggested_received_date = today

    # Automatically suggest one month after the received date
    suggested_next_salary = add_one_month(
        suggested_received_date
    )

    # Initialize forms with both suggested dates
    income_form = IncomeForm(
        initial={
            'date': suggested_received_date,
            'next_salary_date': suggested_next_salary
        }
    )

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

    return render(
        request,
        'transactions.html',
        context
    )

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

    return render(
        request,
        'edit_transaction.html',
        {
            'form': form,
            'expense': expense
        }
    )




# Savings History Page
@login_required
def savings_history(request):

    today = timezone.localdate()

    user_transactions = Expense.objects.filter(
        user=request.user
    ).order_by('date', 'id')

    salary_transactions = list(
        user_transactions.filter(
            transaction_type='Income',
            category='Salary',
            date__lte=today
        ).order_by('date', 'id')
    )

    history = []

    for index, salary in enumerate(salary_transactions):

        cycle_start = salary.date

        if index + 1 < len(salary_transactions):
            cycle_end = salary_transactions[index + 1].date
        else:
            cycle_end = salary.next_salary_date

        cycle_transactions = user_transactions.filter(
            date__gte=cycle_start
        )

        if cycle_end:
            cycle_transactions = cycle_transactions.filter(
                date__lt=cycle_end
            )
        else:
            cycle_transactions = cycle_transactions.filter(
                date__lte=today
            )

        cycle_transactions = cycle_transactions.filter(
            date__lte=today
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

    return render(request, 'savings_history.html', {
        'history': history,
    })


# Savings Overview Page
@login_required
def savings(request):

    from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING

    if request.method == 'POST':
        goal_form = SavingsGoalForm(request.POST)

        if goal_form.is_valid():
            goal = goal_form.save(commit=False)
            goal.user = request.user
            goal.saved_amount = 0
            goal.save()

            return redirect('savings')

    else:
        goal_form = SavingsGoalForm()

    today = timezone.localdate()

    user_transactions = Expense.objects.filter(
        user=request.user,
        date__lte=today
    ).order_by('date', 'id')

    # Total accumulated savings
    total_income = user_transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_expenses = user_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_savings = total_income - total_expenses

    # Find salary transactions
    salary_transactions = list(
        user_transactions.filter(
            transaction_type='Income',
            category='Salary'
        ).order_by('date', 'id')
    )

    # Calculate completed salary cycles
    completed_cycles = []

    for index in range(len(salary_transactions) - 1):

        cycle_start = salary_transactions[index].date
        cycle_end = salary_transactions[index + 1].date

        cycle_transactions = user_transactions.filter(
            date__gte=cycle_start,
            date__lt=cycle_end
        )

        cycle_income = cycle_transactions.filter(
            transaction_type__in=['Income', 'Bonus']
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        cycle_expenses = cycle_transactions.filter(
            transaction_type='Expense'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        completed_cycles.append(cycle_income - cycle_expenses)

    # Analyze the latest three completed cycles
    recent_cycles = completed_cycles[-3:][::-1]

    future_projection = None
    weighted_average = Decimal('0')

    if recent_cycles:

        weights = [
            Decimal('0.50'),
            Decimal('0.30'),
            Decimal('0.20')
        ][:len(recent_cycles)]

        total_weight = sum(weights)

        weighted_average = sum(
            saving * weight
            for saving, weight in zip(recent_cycles, weights)
        ) / total_weight

        weighted_average = weighted_average.quantize(
            Decimal('0.01'),
            rounding=ROUND_HALF_UP
        )

        future_projection = {
            'average_savings': weighted_average,
            'three_cycles': total_savings + (weighted_average * 3),
            'six_cycles': total_savings + (weighted_average * 6),
            'twelve_cycles': total_savings + (weighted_average * 12),
            'cycles_analyzed': len(recent_cycles),
            'trend': (
                'positive' if weighted_average > 0
                else 'negative' if weighted_average < 0
                else 'neutral'
            ),
        }

    # Savings goals
    goals = SavingsGoal.objects.filter(
        user=request.user
    ).order_by('-created_at')

    for goal in goals:

        goal.saved_amount = max(
            total_savings,
            Decimal('0')
        )

        if future_projection and weighted_average > 0:

            remaining = max(
                goal.target_amount - goal.saved_amount,
                Decimal('0')
            )

            goal.estimated_cycles = int(
                (remaining / weighted_average).to_integral_value(
                    rounding=ROUND_CEILING
                )
            )

        else:
            goal.estimated_cycles = None

    context = {
        'total_savings': total_savings,
        'goal_form': goal_form,
        'goals': goals,
        'future_projection': future_projection,
    }

    return render(request, 'savings.html', context)

    # Automatically connect accumulated savings to each goal
    for goal in goals:
        goal.saved_amount = max(total_savings, 0)

    context = {
        'total_savings': total_savings,
        'goal_form': goal_form,
        'goals': goals,
    }

    return render(request, 'savings.html', context)


# Edit Savings Goal
@login_required
def edit_savings_goal(request, goal_id):

    goal = get_object_or_404(
        SavingsGoal,
        id=goal_id,
        user=request.user
    )

    if request.method == 'POST':
        form = SavingsGoalForm(
            request.POST,
            instance=goal
        )

        if form.is_valid():
            form.save()
            return redirect('savings')

    else:
        form = SavingsGoalForm(instance=goal)

    return render(request, 'edit_savings_goal.html', {
        'form': form,
        'goal': goal,
    })


# Delete Savings Goal
@login_required
def delete_savings_goal(request, goal_id):

    if request.method == 'POST':
        goal = get_object_or_404(
            SavingsGoal,
            id=goal_id,
            user=request.user
        )

        goal.delete()

    return redirect('savings')
# Spending Analysis Page
@login_required
def spending_analysis(request):

    today = timezone.localdate()

    user_transactions = Expense.objects.filter(
        user=request.user
    )

    # Find the latest salary received
    current_salary = user_transactions.filter(
        transaction_type='Income',
        category='Salary',
        date__lte=today
    ).order_by('-date', '-id').first()

    if current_salary:

        cycle_start = current_salary.date
        cycle_end = current_salary.next_salary_date

        cycle_transactions = user_transactions.filter(
            date__gte=cycle_start,
            date__lte=today
        )

        if cycle_end:
            cycle_transactions = cycle_transactions.filter(
                date__lt=cycle_end
            )

        # Previous salary cycle
        previous_salary = user_transactions.filter(
            transaction_type='Income',
            category='Salary',
            date__lt=cycle_start
        ).order_by('-date', '-id').first()

        if previous_salary:
            previous_transactions = user_transactions.filter(
                date__gte=previous_salary.date,
                date__lt=cycle_start
            )
        else:
            previous_transactions = user_transactions.none()

    else:
        # Calendar-month fallback before the first salary
        cycle_transactions = user_transactions.filter(
            date__year=today.year,
            date__month=today.month,
            date__lte=today
        )

        from datetime import timedelta

        first_day = today.replace(day=1)
        last_day_previous_month = first_day - timedelta(days=1)

        previous_transactions = user_transactions.filter(
            date__year=last_day_previous_month.year,
            date__month=last_day_previous_month.month
        )

    # Current cycle expenses
    total_expenses = cycle_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Category-wise spending
    category_totals = list(
        cycle_transactions.filter(
            transaction_type='Expense'
        ).values('category').annotate(
            total=Sum('amount')
        ).order_by('-total')
    )

    for category in category_totals:

        category['category_display'] = category['category'].title()

        if total_expenses > 0:
            category['percentage'] = round(
                (category['total'] / total_expenses) * 100,
                1
            )
        else:
            category['percentage'] = 0

    # Highest spending category
    highest_category = (
        category_totals[0] if category_totals else None
    )

    # Previous cycle expenses
    previous_expenses = previous_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    expense_change = total_expenses - previous_expenses

    if previous_expenses > 0:
        expense_change_percent = (
            expense_change / previous_expenses
        ) * 100
    else:
        expense_change_percent = None

    context = {
        'total_expenses': total_expenses,
        'category_totals': category_totals,
        'highest_category': highest_category,
        'previous_expenses': previous_expenses,
        'expense_change': expense_change,
        'expense_change_percent': expense_change_percent,
    }

    return render(
        request,
        'spending_analysis.html',
        context
    )


    # Calculate all-time income
    total_income = user_transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # Calculate all-time expenses
    total_expenses = user_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # Calculate accumulated savings
    total_savings = total_income - total_expenses

    suggestions = []

    # No transaction data yet
    if total_income == 0 and total_expenses == 0:

        suggestions.append({
            'title': 'Start tracking your money ♡',
            'message': 'Add your salary, bonus income and daily expenses. '
                       'We need some real data before suggesting a saving strategy.'
        })

    else:

        # Spending is higher than income
        if total_expenses > total_income:

            suggestions.append({
                'title': 'Your spending needs attention',
                'message': 'Your recorded expenses are higher than your income. '
                           'Review non-essential spending before setting a savings target.'
            })

        # Positive savings
        elif total_savings > 0:

            suggestions.append({
                'title': 'You are building savings ♡',
                'message': 'You have retained ₹'
                           f'{total_savings:,.2f}. '
                           'Try keeping a portion aside for emergencies before planning other goals.'
            })

        # No savings
        elif total_savings == 0:

            suggestions.append({
                'title': 'Start with a small saving goal',
                'message': 'Your recorded income and expenses currently balance out. '
                           'Look for one manageable expense you could reduce.'
            })

        # Check expense ratio
        if total_income > 0:

            expense_ratio = (total_expenses / total_income) * 100

            if expense_ratio > 80:

                suggestions.append({
                    'title': 'Review your spending pattern',
                    'message': 'More than 80% of your recorded income has gone toward expenses. '
                               'Review your categories and identify any flexible costs.'
                })

            elif expense_ratio <= 50 and total_savings > 0:

                suggestions.append({
                    'title': 'Consider strengthening your emergency fund',
                    'message': 'Your recorded expenses are relatively low compared with income. '
                               'Consider building an emergency fund before exploring investments.'
                })

        # Find highest expense category
        category_totals = user_transactions.filter(
            transaction_type='Expense'
        ).values('category').annotate(
            total=Sum('amount')
        ).order_by('-total')

        highest_category = category_totals.first()

        if highest_category:

            suggestions.append({
                'title': f'Keep an eye on {highest_category["category"].title()}',
                'message': 'This is currently your highest spending category. '
                           'Check whether any expenses here can be reduced without affecting your needs.'
            })

    context = {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_savings': total_savings,
        'suggestions': suggestions,
    }

    return render(
        request,
        'personalized_suggestions.html',
        context
    )

# Saving & Investment Ideas Page
@login_required
def investment_ideas(request):

    from decimal import Decimal

    today = timezone.localdate()

    user_transactions = Expense.objects.filter(
        user=request.user,
        date__lte=today
    ).order_by('date', 'id')

    # Calculate total recorded income and expenses
    total_income = user_transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_expenses = user_transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_savings = total_income - total_expenses

    # Find salary transactions
    salary_transactions = list(
        user_transactions.filter(
            transaction_type='Income',
            category='Salary'
        ).order_by('date', 'id')
    )

    # Calculate completed salary cycles
    completed_cycles = []

    for index in range(len(salary_transactions) - 1):

        cycle_start = salary_transactions[index].date
        cycle_end = salary_transactions[index + 1].date

        cycle_transactions = user_transactions.filter(
            date__gte=cycle_start,
            date__lt=cycle_end
        )

        cycle_income = cycle_transactions.filter(
            transaction_type__in=['Income', 'Bonus']
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        cycle_expenses = cycle_transactions.filter(
            transaction_type='Expense'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        completed_cycles.append(cycle_income - cycle_expenses)

    # Analyze recent completed cycles
    recent_cycles = completed_cycles[-3:][::-1]

    average_savings = None
    savings_trend = 'insufficient_data'
    recommendation = None
    recommendation_reason = ''

    if recent_cycles:

        average_savings = sum(recent_cycles) / len(recent_cycles)

        if all(value > 0 for value in recent_cycles):
            savings_trend = 'consistent'

        elif average_savings > 0:
            savings_trend = 'mixed'

        elif average_savings < 0:
            savings_trend = 'negative'

        else:
            savings_trend = 'neutral'

        if average_savings <= 0:
            recommendation = 'savings_account'
            recommendation_reason = (
                'Your recent completed cycles show little or no surplus. '
                'Focus on accessible savings and essential expenses first.'
            )

        elif savings_trend == 'consistent':
            recommendation = 'rd'
            recommendation_reason = (
                'You have retained money across your recent completed '
                'cycles. A recurring deposit may be worth exploring if '
                'you can commit to regular deposits.'
            )

        else:
            recommendation = 'flexible_savings'
            recommendation_reason = (
                'Your savings vary between cycles. Keep money accessible '
                'and work toward a consistent emergency fund before '
                'considering fixed commitments.'
            )

    context = {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_savings': total_savings,
        'average_savings': average_savings,
        'cycles_analyzed': len(recent_cycles),
        'savings_trend': savings_trend,
        'recommendation': recommendation,
        'recommendation_reason': recommendation_reason,
    }

    return render(
        request,
        'investment_ideas.html',
        context
    )

# Budget Management
@login_required
def manage_budgets(request):

    today = timezone.localdate()

    user_transactions = Expense.objects.filter(
        user=request.user
    )

    # Find the latest salary received
    current_salary = user_transactions.filter(
        transaction_type='Income',
        category='Salary',
        date__lte=today
    ).order_by('-date', '-id').first()

    if current_salary:
        cycle_start = current_salary.date
        cycle_end = current_salary.next_salary_date

        if cycle_end is None or cycle_end <= today:
            cycle_end = today + timezone.timedelta(days=1)

    else:
        cycle_start = today.replace(day=1)

        from datetime import timedelta
        next_month = cycle_start.replace(day=28) + timedelta(days=4)
        cycle_end = next_month.replace(day=1)

    # Find the budget for this salary cycle
    budget = Budget.objects.filter(
        user=request.user,
        start_date=cycle_start,
        end_date=cycle_end
    ).first()

    # Create or update the budget
    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget)

        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.start_date = cycle_start
            budget.end_date = cycle_end
            budget.save()

            return redirect('manage_budgets')

    else:
        form = BudgetForm(instance=budget)

    # Calculate current-cycle spending
    cycle_transactions = user_transactions.filter(
        transaction_type='Expense',
        date__gte=cycle_start,
        date__lt=cycle_end
    )

    total_spent = cycle_transactions.aggregate(
        total=Sum('amount')
    )['total'] or 0

    if budget:
        remaining_budget = budget.amount_limit - total_spent

        percentage_used = min(
            (total_spent / budget.amount_limit) * 100,
            100
        ) if budget.amount_limit > 0 else 0

        exceeded = total_spent > budget.amount_limit
        warning = percentage_used >= 80 or exceeded

    else:
        remaining_budget = 0
        percentage_used = 0
        exceeded = False
        warning = False

    context = {
        'form': form,
        'budget': budget,
        'total_spent': total_spent,
        'remaining_budget': remaining_budget,
        'percentage_used': percentage_used,
        'exceeded': exceeded,
        'warning': warning,
        'cycle_start': cycle_start,
        'cycle_end': cycle_end,
    }

    return render(
        request,
        'manage_budgets.html',
        context
    )


# Delete Budget
@login_required
def delete_budget(request, budget_id):

    if request.method == 'POST':
        budget = get_object_or_404(
            Budget,
            id=budget_id,
            user=request.user
        )

        budget.delete()

    return redirect('manage_budgets')


# Future Wealth Calculator options
investment_periods = [1, 2, 3, 4, 5]
# Automatic Investment Profile and Savings Analysis
@login_required
def investment_profile(request):

    from decimal import Decimal

    today = timezone.localdate()

    transactions = Expense.objects.filter(
        user=request.user,
        date__lte=today
    ).order_by('date', 'id')

    # Total recorded income and expenses
    total_income = transactions.filter(
        transaction_type__in=['Income', 'Bonus']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_expenses = transactions.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_savings = total_income - total_expenses

    # Find salary transactions
    salaries = list(
        transactions.filter(
            transaction_type='Income',
            category='Salary'
        ).order_by('date', 'id')
    )

    completed_savings = []
    completed_expenses = []

    # Analyze completed salary cycles
    for index in range(len(salaries) - 1):

        cycle_start = salaries[index].date
        cycle_end = salaries[index + 1].date

        cycle = transactions.filter(
            date__gte=cycle_start,
            date__lt=cycle_end
        )

        income = cycle.filter(
            transaction_type__in=['Income', 'Bonus']
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        expenses = cycle.filter(
            transaction_type='Expense'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        completed_savings.append(income - expenses)
        completed_expenses.append(expenses)

    # Use the latest three completed cycles
    recent_savings = completed_savings[-3:]
    recent_expenses = completed_expenses[-3:]

    # Calculate average savings and expenses
    if recent_savings:

        average_savings = (
            sum(recent_savings) / len(recent_savings)
        )

        average_expenses = (
            sum(recent_expenses) / len(recent_expenses)
        )

        best_savings = max(recent_savings)
        lowest_savings = min(recent_savings)

    else:

        average_savings = Decimal('0')
        average_expenses = Decimal('0')
        best_savings = Decimal('0')
        lowest_savings = Decimal('0')

    # Compare the latest two completed cycles
    savings_trend = 'Not enough data'
    savings_change = Decimal('0')

    if len(completed_savings) >= 2:

        latest_savings = completed_savings[-1]
        previous_savings = completed_savings[-2]

        savings_change = latest_savings - previous_savings

        if savings_change > 0:
            savings_trend = 'Increasing'

        elif savings_change < 0:
            savings_trend = 'Decreasing'

        else:
            savings_trend = 'Steady'

    # Estimate emergency fund using recorded expenses
    emergency_fund_min = average_expenses * 3
    emergency_fund_max = average_expenses * 6

    # Do not recommend investing negative savings
    estimated_available_savings = max(
        total_savings,
        Decimal('0')
    )

    # Initial emergency fund allocation target
    emergency_fund_target = min(
        estimated_available_savings,
        emergency_fund_min
    )

    remaining_for_investment = max(
        estimated_available_savings - emergency_fund_target,
        Decimal('0')
    )

    # Illustrative monthly savings distribution
    monthly_savings_capacity = max(
        average_savings,
        Decimal('0')
    )

    emergency_monthly = (
        monthly_savings_capacity * Decimal('0.50')
    )

    fixed_income_monthly = (
        monthly_savings_capacity * Decimal('0.30')
    )

    mutual_fund_monthly = (
        monthly_savings_capacity * Decimal('0.20')
    )


    # Selected calculator period
    try:
        selected_years = int(request.GET.get('years', 3))
    except (TypeError, ValueError):
        selected_years = 3

    if selected_years < 1 or selected_years > 40:
        selected_years = 3

    investment_periods = [selected_years]

    # Future Wealth Calculator calculations

    annual_fixed_rate = Decimal('0.06')

    mutual_fund_rates = {
        'conservative': Decimal('0.08'),
        'moderate': Decimal('0.10'),
        'optimistic': Decimal('0.12'),
    }

    wealth_projections = []

    for years in [selected_years]:

        months = years * 12

        # Emergency savings: no interest assumed
        emergency_principal = emergency_monthly * months

        # Recurring fixed-income deposits
        monthly_fixed_rate = annual_fixed_rate / Decimal('12')

        fixed_value = Decimal('0')

        for month in range(months):
            fixed_value = (
                fixed_value * (1 + monthly_fixed_rate)
                + fixed_income_monthly
            )

        fixed_principal = fixed_income_monthly * months

        # Mutual fund SIP scenarios
        mutual_fund_projections = {}

        for scenario, annual_rate in mutual_fund_rates.items():

            monthly_rate = annual_rate / Decimal('12')
            mutual_value = Decimal('0')

            for month in range(months):
                mutual_value = (
                    mutual_value * (1 + monthly_rate)
                    + mutual_fund_monthly
                )

            mutual_fund_projections[scenario] = {
                'invested': mutual_fund_monthly * months,
                'value': mutual_value,
                'profit': mutual_value - (mutual_fund_monthly * months),
            }

        total_invested = (
            emergency_principal
            + fixed_principal
            + mutual_fund_monthly * months
        )

        moderate_total = (
            emergency_principal
            + fixed_value
            + mutual_fund_projections['moderate']['value']
        )

        wealth_projections.append({
            'years': years,
            'total_invested': total_invested,
            'emergency_value': emergency_principal,
            'fixed_value': fixed_value,
            'fixed_invested': fixed_principal,
            'moderate_total': moderate_total,
            'moderate_profit': moderate_total - total_invested,
            'mutual_fund_projections': mutual_fund_projections,
        })

    # Selected calculator period
    try:
        selected_years = int(request.GET.get('years', 3))
    except (TypeError, ValueError):
        selected_years = 3

    if selected_years < 1 or selected_years > 40:
        selected_years = 3

    # Data sent to the HTML template
    context = {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_savings': total_savings,

        'average_savings': average_savings,
        'average_expenses': average_expenses,
        'cycles_analyzed': len(recent_savings),

        'best_savings': best_savings,
        'lowest_savings': lowest_savings,
        'savings_trend': savings_trend,
        'savings_change': savings_change,

        'emergency_fund_min': emergency_fund_min,
        'emergency_fund_max': emergency_fund_max,
        'emergency_fund_target': emergency_fund_target,

        'estimated_available_savings': estimated_available_savings,
        'remaining_for_investment': remaining_for_investment,

        'monthly_savings_capacity': monthly_savings_capacity,
        'emergency_monthly': emergency_monthly,
        'fixed_income_monthly': fixed_income_monthly,
        'mutual_fund_monthly': mutual_fund_monthly,

        'investment_periods': investment_periods,
        'selected_years': selected_years,
        'wealth_projections': wealth_projections,
    }

    return render(
        request,
        'investment_profile.html',
        context
    )

@login_required
def my_money_wrapped(request):
    import calendar
    from datetime import date, timedelta

    today = timezone.localdate()

    # Read selected month and year
    try:
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))

        if not (1 <= month <= 12 and 2000 <= year <= 2100):
            raise ValueError

    except (TypeError, ValueError):
        year = today.year
        month = today.month

    first_day = date(year, month, 1)

    if month == 12:
        next_month_date = date(year + 1, 1, 1)
    else:
        next_month_date = date(year, month + 1, 1)

    last_day = next_month_date - timedelta(days=1)

    # Fetch only this user's transactions
    transactions = Expense.objects.filter(
        user=request.user,
        date__gte=first_day,
        date__lte=last_day
    ).order_by('date', 'id')

    # Group transactions by date
    daily_data = {}

    for transaction in transactions:
        transaction_date = transaction.date

        if transaction_date not in daily_data:
            daily_data[transaction_date] = {
                'transactions': [],
                'income': 0,
                'expenses': 0
            }

        daily_data[transaction_date]['transactions'].append(transaction)

        if transaction.transaction_type in ['Income', 'Bonus']:
            daily_data[transaction_date]['income'] += transaction.amount
        elif transaction.transaction_type == 'Expense':
            daily_data[transaction_date]['expenses'] += transaction.amount

    # Selected date
    try:
        selected_day = int(request.GET.get('day', today.day))

        if not 1 <= selected_day <= last_day.day:
            raise ValueError

    except (TypeError, ValueError):
        selected_day = (
            today.day
            if today.month == month and today.year == year
            else 1
        )

    selected_date = date(year, month, selected_day)

    selected_data = daily_data.get(selected_date, {
        'transactions': [],
        'income': 0,
        'expenses': 0
    })

    # Build calendar weeks, Sunday to Saturday
    calendar_generator = calendar.Calendar(firstweekday=6)
    month_weeks = calendar_generator.monthdayscalendar(year, month)

    weeks = []

    for week in month_weeks:
        week_days = []

        for day_number in week:
            if day_number == 0:
                week_days.append(None)
                continue

            current_date = date(year, month, day_number)
            day_data = daily_data.get(current_date, {
                'income': 0,
                'expenses': 0
            })

            week_days.append({
                'number': day_number,
                'income': day_data['income'],
                'expenses': day_data['expenses'],
                'is_today': current_date == today,
                'is_selected': current_date == selected_date
            })

        weeks.append(week_days)

    # Monthly totals
    monthly_income = sum(
        (item['income'] for item in daily_data.values()), 0
    )
    monthly_expenses = sum(
        (item['expenses'] for item in daily_data.values()), 0
    )

    previous_date = first_day - timedelta(days=1)

    context = {
        'month_name': calendar.month_name[month],
        'year': year,
        'month': month,
        'weeks': weeks,
        'selected_date': selected_date,
        'selected_transactions': selected_data['transactions'],
        'daily_income': selected_data['income'],
        'daily_expenses': selected_data['expenses'],
        'monthly_income': monthly_income,
        'monthly_expenses': monthly_expenses,
        'previous_month': previous_date.month,
        'previous_year': previous_date.year,
        'next_month': next_month_date.month,
        'next_year': next_month_date.year,
    }

    return render(request, 'my_money_wrapped.html', context)
