from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    # Dashboard view
    path('', views.ReportsDashboardView.as_view(), name='dashboard'),
    
    # These will be implemented later
    # path('messages/', views.MessagesReportView.as_view(), name='messages'),
    # path('usage/', views.UsageReportView.as_view(), name='usage'),
    # path('export/', views.ExportReportView.as_view(), name='export'),
]
