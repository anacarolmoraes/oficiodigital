from django.urls import path
from . import views

app_name = 'templates'

urlpatterns = [
    # List templates
    path('', views.TemplateListView.as_view(), name='list'),
    
    # Create template
    path('create/', views.TemplateCreateView.as_view(), name='create'),
    
    # Update template
    path('<int:pk>/edit/', views.TemplateUpdateView.as_view(), name='update'),
    
    # Detail view for a template
    path('<int:pk>/', views.TemplateDetailView.as_view(), name='detail'),
    
    # Delete template
    path('<int:pk>/delete/', views.TemplateDeleteView.as_view(), name='delete'),
]
