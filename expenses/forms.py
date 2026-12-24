
from django import forms
from .models import Expense


# Monthly Salary Form
class IncomeForm(forms.ModelForm):

    class Meta:
        model = Expense
        fields = ['amount', 'date', 'next_salary_date']

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'next_salary_date': forms.DateInput(attrs={'type': 'date'})
        }

        labels = {
            'amount': 'Salary Amount',
            'date': 'Salary Received Date',
            'next_salary_date': 'Next Expected Salary Date'
        }

    def save(self, commit=True):
        income = super().save(commit=False)
        income.title = 'Monthly Salary'
        income.category = 'Salary'
        income.transaction_type = 'Income'

        if commit:
            income.save()

        return income


# Bonus Money Form
class BonusForm(forms.ModelForm):

    BONUS_SOURCES = [
        ('Freelance', 'Freelance'),
        ('Gift', 'Gift'),
        ('Refund', 'Refund'),
        ('Bonus', 'Bonus'),
        ('Other', 'Other'),
    ]

    category = forms.ChoiceField(
        choices=BONUS_SOURCES,
        label='Where did this money come from?'
    )

    class Meta:
        model = Expense
        fields = ['amount', 'category', 'date']

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'})
        }

    def save(self, commit=True):
        bonus = super().save(commit=False)
        bonus.title = bonus.category
        bonus.transaction_type = 'Bonus'

        if commit:
            bonus.save()

        return bonus


# Daily Expense Form
class ExpenseForm(forms.ModelForm):

    class Meta:
        model = Expense
        fields = ['title', 'amount', 'category', 'date']

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'})
        }

    def save(self, commit=True):
        expense = super().save(commit=False)
        expense.transaction_type = 'Expense'

        if commit:
            expense.save()

        return expense


# Edit Existing Transaction Form
class TransactionEditForm(forms.ModelForm):

    class Meta:
        model = Expense
        fields = [
            'title',
            'amount',
            'category',
            'date',
            'next_salary_date'
        ]

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'next_salary_date': forms.DateInput(attrs={'type': 'date'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Show next salary date only for salary transactions
        if (
            self.instance
            and self.instance.transaction_type == 'Income'
            and self.instance.category == 'Salary'
        ):
            self.fields['next_salary_date'].label = (
                'Next Expected Salary Date'
            )
        else:
            self.fields.pop('next_salary_date')
