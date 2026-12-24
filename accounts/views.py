
from decimal import Decimal, InvalidOperation
from django.utils import timezone
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages

from .forms import SignupForm
from .models import UserProfile


# User Signup
def signup(request):

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save()

            UserProfile.objects.create(
                user=user,
                initial_balance=0
            )

            login(request, user)
            return redirect('home')

    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {
        'form': form
    })


# User Login
def user_login(request):

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {
        'form': form
    })


# User Logout
def user_logout(request):

    logout(request)
    return redirect('login')


# Initial Bank Balance Setup
@login_required
def set_initial_balance(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        try:
            amount = Decimal(
                request.POST.get('initial_balance', '')
            )

            if not amount.is_finite() or amount < 0:
                raise ValueError

            profile.initial_balance = amount
            profile.balance_date = timezone.localdate()
            profile.save()

            return redirect('home')

        except (InvalidOperation, ValueError):
            messages.error(
                request,
                "Please enter a valid non-negative balance."
            )

    return render(request, 'accounts/set_initial_balance.html', {
        'profile': profile
    })
