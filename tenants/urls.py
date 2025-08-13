from django.urls import path
from . import views

app_name = 'tenants'

urlpatterns = [
    # List tenants for current user (via memberships)
    path('', views.TenantListView.as_view(), name='list'),
    
    # Tenant detail by slug
    path('<slug:slug>/', views.TenantDetailView.as_view(), name='detail'),
    
    # Tenant management (create, update, delete)
    path('create/', views.TenantCreateView.as_view(), name='create'),
    path('<slug:slug>/edit/', views.TenantUpdateView.as_view(), name='update'),
    path('<slug:slug>/delete/', views.TenantDeleteView.as_view(), name='delete'),
    
    # Membership management
    path('<slug:slug>/members/', views.MembershipListView.as_view(), name='members'),
    path('<slug:slug>/members/add/', views.MembershipCreateView.as_view(), name='add_member'),
    path('<slug:slug>/members/<int:pk>/edit/', views.MembershipUpdateView.as_view(), name='update_member'),
    path('<slug:slug>/members/<int:pk>/delete/', views.MembershipDeleteView.as_view(), name='delete_member'),
]
