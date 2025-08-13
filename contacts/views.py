from django import forms
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from tenants.models import Tenant
from .models import Contact


class ContactForm(forms.ModelForm):
    """Form for creating and updating contacts."""
    class Meta:
        model = Contact
        fields = ['name', 'email', 'phone', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        help_texts = {
            'phone': 'Formato: +55 (11) 99999-9999',
        }


class ContactListView(LoginRequiredMixin, ListView):
    """
    View to list contacts for the current user's tenants.
    
    Shows all contacts from tenants the user is a member of.
    """
    model = Contact
    template_name = 'contacts/contact_list.html'
    context_object_name = 'contacts'
    paginate_by = 20
    
    def get_queryset(self):
        """Filter contacts based on the user's tenants."""
        user = self.request.user
        
        # Get all tenants the user is a member of
        user_tenants = Tenant.objects.filter(memberships__user=user)
        
        # Filter contacts by user's tenants
        queryset = Contact.objects.filter(tenant__in=user_tenants)
        
        # Apply search if provided
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                models.Q(name__icontains=search) | 
                models.Q(email__icontains=search) | 
                models.Q(phone__icontains=search)
            )
        
        return queryset.order_by('name', 'email')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Contatos'
        context['search'] = self.request.GET.get('search', '')
        return context


class ContactDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """
    View to display contact details.
    
    Ensures that the contact belongs to one of the user's tenants.
    """
    model = Contact
    template_name = 'contacts/contact_detail.html'
    context_object_name = 'contact'
    
    def test_func(self):
        """Check if the contact belongs to one of the user's tenants."""
        contact = self.get_object()
        user_tenants = Tenant.objects.filter(memberships__user=self.request.user)
        return contact.tenant in user_tenants
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.name or 'Detalhes do Contato'
        return context


class ContactCreateView(LoginRequiredMixin, CreateView):
    """
    View to create a new contact.
    
    Assigns the tenant from request.tenant or the user's first membership.
    Sets created_by to the current user.
    """
    model = Contact
    form_class = ContactForm
    template_name = 'contacts/contact_form.html'
    success_url = reverse_lazy('contacts:list')
    
    def form_valid(self, form):
        """Set the tenant and created_by fields."""
        # Create contact but don't save yet
        contact = form.save(commit=False)
        
        # Set created_by to current user
        contact.created_by = self.request.user
        
        # Set the tenant from request.tenant if available, otherwise use user's first membership
        if hasattr(self.request, 'tenant') and self.request.tenant:
            contact.tenant = self.request.tenant
        else:
            # Get the user's first membership's tenant
            user_membership = self.request.user.memberships.first()
            if user_membership:
                contact.tenant = user_membership.tenant
            else:
                # No tenant found - redirect with error
                messages.error(self.request, 'Você não possui uma organização. Por favor, crie ou junte-se a uma organização primeiro.')
                return redirect('tenants:list')
        
        # Save the contact
        contact.save()
        
        messages.success(self.request, f'Contato "{contact}" criado com sucesso!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Novo Contato'
        return context


class ContactUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View to update an existing contact.
    
    Ensures that the contact belongs to one of the user's tenants.
    """
    model = Contact
    form_class = ContactForm
    template_name = 'contacts/contact_form.html'
    
    def test_func(self):
        """Check if the contact belongs to one of the user's tenants."""
        contact = self.get_object()
        user_tenants = Tenant.objects.filter(memberships__user=self.request.user)
        return contact.tenant in user_tenants
    
    def get_success_url(self):
        """Redirect to the contact detail page after successful update."""
        return reverse_lazy('contacts:detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        """Show success message after updating the contact."""
        response = super().form_valid(form)
        messages.success(self.request, f'Contato "{self.object}" atualizado com sucesso!')
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Editar {self.object}'
        return context


class ContactDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View to delete a contact.
    
    Ensures that the contact belongs to one of the user's tenants.
    """
    model = Contact
    template_name = 'contacts/contact_confirm_delete.html'
    success_url = reverse_lazy('contacts:list')
    
    def test_func(self):
        """Check if the contact belongs to one of the user's tenants."""
        contact = self.get_object()
        user_tenants = Tenant.objects.filter(memberships__user=self.request.user)
        return contact.tenant in user_tenants
    
    def delete(self, request, *args, **kwargs):
        """Show success message after deleting the contact."""
        contact = self.get_object()
        messages.success(request, f'Contato "{contact}" excluído com sucesso!')
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Excluir {self.object}'
        return context
