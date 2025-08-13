from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    # Inbox (list of messages)
    path('', views.InboxView.as_view(), name='inbox'),
    
    # Send message form
    path('send/', views.SendMessageView.as_view(), name='send'),
    
    # Message detail
    path('<uuid:id>/', views.MessageDetailView.as_view(), name='detail'),
]
