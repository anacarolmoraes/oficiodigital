from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'billing'

urlpatterns = [
    # Summary view (placeholder)
    path('', views.BillingSummaryView.as_view(), name='summary'),
    
    # These will be implemented later
    # path('subscriptions/', views.SubscriptionListView.as_view(), name='subscriptions'),
    # path('subscriptions/<int:pk>/', views.SubscriptionDetailView.as_view(), name='subscription_detail'),
    # path('invoices/', views.InvoiceListView.as_view(), name='invoices'),
    # path('invoices/<int:pk>/', views.InvoiceDetailView.as_view(), name='invoice_detail'),
    # path('invoices/<int:pk>/pay/', views.InvoicePayView.as_view(), name='invoice_pay'),
]
