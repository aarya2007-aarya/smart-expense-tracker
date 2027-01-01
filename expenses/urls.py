from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('transactions/', views.transactions, name='transactions'),

    path(
        'savings-history/',
        views.savings_history,
        name='savings_history'
    ),

    path(
        'savings/',
        views.savings,
        name='savings'
    ),

    path(
        'savings/edit/<int:goal_id>/',
        views.edit_savings_goal,
        name='edit_savings_goal'
    ),

    path(
        'savings/delete/<int:goal_id>/',
        views.delete_savings_goal,
        name='delete_savings_goal'
    ),

    path(
        'delete/<int:expense_id>/',
        views.delete_transaction,
        name='delete_transaction'
    ),

    path(
        'edit/<int:expense_id>/',
        views.edit_transaction,
        name='edit_transaction'
    ),
    path(
    'insights/spending/',
    views.spending_analysis,
    name='spending_analysis'
    ),
    path(
    'insights/investment-ideas/',
    views.investment_ideas,
    name='investment_ideas'
    ),
    path(
        'budget/',
        views.manage_budgets,
        name='manage_budgets'
    ),

    path(
        'budget/delete/<int:budget_id>/',
        views.delete_budget,
        name='delete_budget'
    ),

        path(
        'insights/investment-profile/',
        views.investment_profile,
        name='investment_profile'
    ),
        path(
        'my-money-wrapped/',
        views.my_money_wrapped,
        name='my_money_wrapped'
    ),
 
]