
from django.contrib import admin
from .models import Expense, SavingsGoal, Budget, InvestmentProfile

admin.site.register(Expense)
admin.site.register(SavingsGoal)
admin.site.register(Budget)
admin.site.register(InvestmentProfile)
