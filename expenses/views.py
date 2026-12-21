
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404

from .models import Expense
from .forms import ExpenseForm


# Dashboard
def home(request):

    expenses = Expense.objects.all().order_by('-id')

    total_income = Expense.objects.filter(
        transaction_type='Income'
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_expenses = Expense.objects.filter(
        transaction_type='Expense'
    ).aggregate(total=Sum('amount'))['total'] or 0

    balance = total_income - total_expenses

    context = {
        'expenses': expenses,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
    }

    return render(request, 'home.html', context)


# Transactions page
def transactions(request):

    if request.method == 'POST':
        form = ExpenseForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('transactions')

    else:
        form = ExpenseForm()

    expenses = Expense.objects.all().order_by('-id')

    return render(request, 'transactions.html', {
        'form': form,
        'expenses': expenses
    })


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
        form = ExpenseForm(request.POST, instance=expense)

        if form.is_valid():
            form.save()
            return redirect('transactions')

    else:
        form = ExpenseForm(instance=expense)

    return render(request, 'edit_transaction.html', {
        'form': form
    })
