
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
