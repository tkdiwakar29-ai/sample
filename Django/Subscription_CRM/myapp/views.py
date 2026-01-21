from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta

from .models import Plan, Subscription, Invoice


# -------------------------
# USER REGISTER
# -------------------------

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, 'register.html')



# -------------------------
# USER LOGIN
# -------------------------

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('plans')
        else:
            messages.error(request, "Invalid credentials")

    return render(request, 'login.html')



# -------------------------
# USER LOGOUT
# -------------------------

def logout_view(request):
    logout(request)
    return redirect('login')



# -------------------------
# PLAN LIST
# -------------------------

def plan_list_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    plans = Plan.objects.filter(is_active=True)
    return render(request, 'plan_list.html', {'plans': plans})



# -------------------------
# SUBSCRIBE TO PLAN
# -------------------------

def subscribe_view(request, plan_id):
    if not request.user.is_authenticated:
        return redirect('login')

    try:
        plan = Plan.objects.get(id=plan_id)
    except Plan.DoesNotExist:
        messages.error(request, "Plan not found!")
        return redirect('plans')

    start_date = timezone.now().date()

    # BILLING CALCULATION
    if plan.plan_type == "MONTHLY":
        end_date = start_date + timedelta(days=30)
    else:
        end_date = start_date + timedelta(days=365)

    next_billing = end_date

    # CREATE SUBSCRIPTION
    subscription = Subscription.objects.create(
        user=request.user,
        plan=plan,
        start_date=start_date,
        end_date=end_date,
        next_billing_date=end_date,
        status="ACTIVE"
    )

    # CREATE FIRST INVOICE (CORRECT FIELDS)
    Invoice.objects.create(
        subscription=subscription,
        invoice_no=f"INV-{subscription.id}-{plan.id}",
        amount=plan.price,
        created_date=start_date,
        due_date=start_date + timedelta(days=5),
        status="PENDING"
    )

    messages.success(request, "Subscription activated successfully!")
    return redirect('dashboard')



# -------------------------
# USER DASHBOARD
# -------------------------

def dashboard_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    subscriptions = Subscription.objects.filter(user=request.user)
    invoices = Invoice.objects.filter(subscription__in=subscriptions)

    context = {
        'subscriptions': subscriptions,
        'invoices': invoices,
    }

    return render(request, 'dashboard.html', context)




# invoice
def user_invoices(request):
    invoices = Invoice.objects.filter(subscription__user=request.user)
    return render(request, "user_invoices.html", {"invoices": invoices})


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Invoice

@login_required
def user_invoice_list(request):
    invoices = Invoice.objects.filter(subscription__user=request.user).order_by('-created_date')
    return render(request, "user_invoice_list.html", {"invoices": invoices})


# views.py
from django.shortcuts import render

def dashboard_view(request):
    return render(request, "navbar_test.html")  # navbar_test.html has the code I gave
from django.shortcuts import render
from .models import Subscription, Invoice

@login_required
def dashboard_view(request):
    subscriptions = Subscription.objects.filter(user=request.user)
    invoices = Invoice.objects.filter(subscription__in=subscriptions)

    context = {
        'subscriptions': subscriptions,
        'invoices': invoices
    }
    return render(request, 'dashboard.html', context)
