
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    initial_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    balance_date = models.DateField(
        default=timezone.localdate
    )

    def __str__(self):
        return f"{self.user.username}'s Profile"
