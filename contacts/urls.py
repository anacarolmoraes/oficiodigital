from django.urls import path
from . import views

app_name = 'contacts'

urlpatterns = [
    # List contacts
    path('', views.ContactListView.as_view(), name='list'),
    
    # Create contact
    path('create/', views.ContactCreateView.as_view(), name='create'),
    
    # Update contact
    path('<int:pk>/edit/', views.ContactUpdateView.as_view(), name='update'),
    
    # Detail view for a contact
    path('<int:pk>/', views.ContactDetailView.as_view(), name='detail'),
    
    # Delete contact
    path('<int:pk>/delete/', views.ContactDeleteView.as_view(), name='delete'),
]
