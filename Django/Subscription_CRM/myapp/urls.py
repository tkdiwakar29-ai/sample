from django.urls import path
from . import views

urlpatterns = [
    path('', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('plans/', views.plan_list_view, name='plans'),
    path('subscribe/<int:plan_id>/', views.subscribe_view, name='subscribe'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('invoices/', views.user_invoice_list, name='invoice_list'),
]



    # path("my-invoices/", views.user_invoice_list, name="user_invoice_list"),

