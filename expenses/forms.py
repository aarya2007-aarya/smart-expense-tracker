
from django import forms
from .models import (
    Expense,
    SavingsGoal,
    Budget,
    InvestmentProfile
)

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


# Savings Goal Form
class SavingsGoalForm(forms.ModelForm):

    class Meta:
        model = SavingsGoal

        fields = [
            'title',
            'target_amount',
            'target_date'
        ]

        widgets = {
            'target_date': forms.DateInput(
                attrs={'type': 'date'}
            )
        }

        labels = {
            'title': 'What are you saving for?',
            'target_amount': 'Target Amount (₹)',
            'target_date': 'Target Date (Optional)'
        }

    def clean(self):
        cleaned_data = super().clean()

        target = cleaned_data.get('target_amount')

        if target is not None and target <= 0:
            self.add_error(
                'target_amount',
                'Target amount must be greater than zero.'
            )

        return cleaned_data

class BudgetForm(forms.ModelForm):

    class Meta:
        model = Budget
        fields = ['amount_limit']

        widgets = {
            'amount_limit': forms.NumberInput(attrs={
                'placeholder': 'Enter your overall spending budget',
                'min': '1'
            })
        }

        labels = {
            'amount_limit': 'Overall Budget Limit (₹)'
        }

    def clean_amount_limit(self):
        amount = self.cleaned_data['amount_limit']

        if amount <= 0:
            raise forms.ValidationError(
                'Budget limit must be greater than zero.'
            )

        return amount

# Investment Profile Form
class InvestmentProfileForm(forms.ModelForm):

    class Meta:
        model = InvestmentProfile

        fields = [
            'emergency_fund_amount',
            'monthly_commitments',
            'existing_investments',
            'risk_preference',
            'investment_horizon'
        ]

        widgets = {
            'emergency_fund_amount': forms.NumberInput(attrs={
                'placeholder': 'Enter your emergency savings',
                'min': '0'
            }),

            'monthly_commitments': forms.NumberInput(attrs={
                'placeholder': 'Enter your monthly commitments',
                'min': '0'
            }),

            'existing_investments': forms.Textarea(attrs={
                'placeholder': 'Mention your existing investments, if any',
                'rows': 3
            })
        }

        labels = {
            'emergency_fund_amount': 'Current Emergency Fund (₹)',
            'monthly_commitments': 'Monthly Financial Commitments (₹)',
            'existing_investments': 'Existing Investments',
            'risk_preference': 'Investment Risk Preference',
            'investment_horizon': 'Investment Time Horizon'
        }

    def clean_emergency_fund_amount(self):
        amount = self.cleaned_data['emergency_fund_amount']

        if amount < 0:
            raise forms.ValidationError(
                'Emergency fund cannot be negative.'
            )

        return amount

    def clean_monthly_commitments(self):
        amount = self.cleaned_data['monthly_commitments']

        if amount < 0:
            raise forms.ValidationError(
                'Monthly commitments cannot be negative.'
            )

        return amount
    
    

