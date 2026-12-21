from django.shortcuts import render, redirect, get_object_or_404
from .models import Expense
from .forms import ExpenseForm

def home(request):
    expenses = Expense.objects.all()

    return render(request, 'home.html', {'expenses': expenses})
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

def delete_transaction(request, expense_id):

    if request.method == 'POST':
        expense = get_object_or_404(Expense, id=expense_id)
        expense.delete()

    return redirect('transactions')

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