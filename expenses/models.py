
from django.db import models
from django.conf import settings
from django.utils import timezone


class Expense(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='transactions'
    )

    title = models.CharField(max_length=100)

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    category = models.CharField(max_length=50)

    transaction_type = models.CharField(
        max_length=10,
        default='Expense'
    )

    date = models.DateField(default=timezone.localdate)

    next_salary_date = models.DateField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title


class SavingsGoal(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='savings_goals'
    )

    title = models.CharField(max_length=100)

    target_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    saved_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    target_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title

    @property
    def progress(self):
        if self.target_amount <= 0:
            return 0

        percentage = (self.saved_amount / self.target_amount) * 100
        return min(percentage, 100)

class Budget(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='budgets'
    )

    amount_limit = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    start_date = models.DateField()

    end_date = models.DateField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Budget - {self.user}"

class InvestmentProfile(models.Model):

    RISK_CHOICES = [
        ('low', 'Low'),
        ('moderate', 'Moderate'),
        ('high', 'High'),
    ]

    HORIZON_CHOICES = [
        ('short', 'Short-term (Less than 3 years)'),
        ('medium', 'Medium-term (3–5 years)'),
        ('long', 'Long-term (More than 5 years)'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='investment_profile'
    )

    emergency_fund_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    monthly_commitments = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    existing_investments = models.TextField(
        blank=True
    )

    risk_preference = models.CharField(
        max_length=10,
        choices=RISK_CHOICES,
        default='low'
    )

    investment_horizon = models.CharField(
        max_length=10,
        choices=HORIZON_CHOICES,
        default='medium'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Investment Profile - {self.user}"
