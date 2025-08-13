from django import forms
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, DetailView, FormView

from tenants.models import Tenant
from .models import Message, MessageStatusEvent, Tag, Attachment
from .tasks import send_message_task


class MessageFilterForm(forms.Form):
    """Form for filtering messages in the inbox."""
    STATUS_CHOICES = [('', 'Todos os status')] + list(Message.STATUS_CHOICES)
    CHANNEL_CHOICES = [('', 'Todos os canais')] + list(Message.CHANNEL_CHOICES)
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES, 
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    channel = forms.ChoiceField(
        choices=CHANNEL_CHOICES, 
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por assunto, destinatário...'
        })
    )


class InboxView(LoginRequiredMixin, ListView):
    """
    View to display the user's message inbox.
    
    Shows all messages for the user's tenants, with filtering options.
    """
    model = Message
    template_name = 'messaging/inbox.html'
    context_object_name = 'messages'
    paginate_by = 20
    
    def get_queryset(self):
        """
        Filter messages based on the user's tenants and any applied filters.
        
        For MVP, show all messages from the user's tenants.
        """
        user = self.request.user
        
        # Get all tenants the user is a member of
        user_tenants = Tenant.objects.filter(memberships__user=user)
        
        # Base queryset - filter by user's tenants
        queryset = Message.objects.filter(tenant__in=user_tenants)
        
        # Apply filters from the form
        form = MessageFilterForm(self.request.GET or None)
        if form.is_valid():
            status = form.cleaned_data.get('status')
            channel = form.cleaned_data.get('channel')
            search = form.cleaned_data.get('search')
            
            if status:
                queryset = queryset.filter(status=status)
            
            if channel:
                queryset = queryset.filter(channel=channel)
            
            if search:
                queryset = queryset.filter(
                    Q(subject__icontains=search) | 
                    Q(to_email__icontains=search) | 
                    Q(to_phone__icontains=search)
                )
        
        # Order by created_at descending (newest first)
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        """Add filter form to context."""
        context = super().get_context_data(**kwargs)
        context['filter_form'] = MessageFilterForm(self.request.GET or None)
        context['title'] = 'Caixa de Entrada'
        return context


class MessageForm(forms.ModelForm):
    """Form for sending a new message."""
    
    class Meta:
        model = Message
        fields = ['channel', 'to_email', 'to_phone', 'subject', 'body_text']
        widgets = {
            'channel': forms.Select(attrs={'class': 'form-select'}),
            'to_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'to_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'body_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }
    
    def clean(self):
        """
        Validate that the appropriate recipient field is filled based on the channel.
        """
        cleaned_data = super().clean()
        channel = cleaned_data.get('channel')
        to_email = cleaned_data.get('to_email')
        to_phone = cleaned_data.get('to_phone')
        
        if channel == Message.CHANNEL_EMAIL and not to_email:
            self.add_error('to_email', 'Email é obrigatório para envio por email.')
        
        if channel in [Message.CHANNEL_SMS, Message.CHANNEL_WHATSAPP] and not to_phone:
            self.add_error('to_phone', 'Telefone é obrigatório para envio por SMS ou WhatsApp.')
        
        return cleaned_data


class SendMessageView(LoginRequiredMixin, FormView):
    """
    View for sending a new message.
    
    Provides a form for the user to enter message details and sends
    the message when the form is submitted.
    """
    template_name = 'messaging/send_message.html'
    form_class = MessageForm
    success_url = reverse_lazy('messaging:inbox')
    
    def get_form(self, form_class=None):
        """Initialize the form with default values."""
        form = super().get_form(form_class)
        
        # Set initial channel based on query param if provided
        channel = self.request.GET.get('channel')
        if channel in dict(Message.CHANNEL_CHOICES):
            form.initial['channel'] = channel
        
        return form
    
    def form_valid(self, form):
        """
        Process the form submission and create a new message.
        
        Sets the tenant from the user's first membership or request.tenant,
        sets the sender to the current user, and enqueues a Celery task
        to send the message.
        """
        # Create message but don't save yet
        message = form.save(commit=False)
        
        # Set the sender to the current user
        message.sender = self.request.user
        
        # Set the tenant from request.tenant if available, otherwise use user's first membership
        if hasattr(self.request, 'tenant') and self.request.tenant:
            message.tenant = self.request.tenant
        else:
            # Get the user's first membership's tenant
            user_membership = self.request.user.memberships.first()
            if user_membership:
                message.tenant = user_membership.tenant
            else:
                # No tenant found - redirect with error
                messages.error(self.request, 'Você não possui uma organização. Por favor, crie ou junte-se a uma organização primeiro.')
                return redirect('tenants:list')
        
        # Compute content hash and save
        message.compute_content_hash()
        message.status = Message.STATUS_QUEUED
        message.save()
        
        # Add initial status event
        message.add_status_event(MessageStatusEvent.EVENT_QUEUED)
        
        # Enqueue Celery task to send the message
        send_message_task.delay(str(message.id))
        
        # Show success message and redirect
        messages.success(
            self.request, 
            f'Mensagem "{message.subject}" enfileirada para envio por {message.get_channel_display()}.'
        )
        
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        """Add title to context."""
        context = super().get_context_data(**kwargs)
        context['title'] = 'Enviar Mensagem'
        return context


class MessageDetailView(LoginRequiredMixin, DetailView):
    """
    View to display the details of a message.
    
    Shows the message content, status events, and attachments.
    """
    model = Message
    template_name = 'messaging/message_detail.html'
    context_object_name = 'message'
    pk_url_kwarg = 'id'
    
    def get_queryset(self):
        """
        Filter messages based on the user's tenants.
        
        Ensures that users can only view messages from their tenants.
        """
        user = self.request.user
        user_tenants = Tenant.objects.filter(memberships__user=user)
        return Message.objects.filter(tenant__in=user_tenants)
    
    def get_context_data(self, **kwargs):
        """Add status events and title to context."""
        context = super().get_context_data(**kwargs)
        
        # Get status events for this message
        context['status_events'] = self.object.status_events.order_by('-created_at')
        
        # Get attachments for this message
        context['attachments'] = self.object.attachments.all()
        
        context['title'] = f'Mensagem: {self.object.subject}'
        return context
