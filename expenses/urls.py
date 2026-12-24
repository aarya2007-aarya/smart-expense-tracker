
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('transactions/', views.transactions, name='transactions'),
    path('savings-history/', views.savings_history, name='savings_history'),
    path('delete/<int:expense_id>/', views.delete_transaction, name='delete_transaction'),
    path('edit/<int:expense_id>/', views.edit_transaction, name='edit_transaction'),
]
