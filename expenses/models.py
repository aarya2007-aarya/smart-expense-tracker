
from django.db import models
from django.utils import timezone


class Expense(models.Model):

    title = models.CharField(max_length=100)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    category = models.CharField(max_length=50)

    transaction_type = models.CharField(
        max_length=10,
        default='Expense'
    )

    date = models.DateField(default=timezone.localdate)

    def __str__(self):
        return self.title

