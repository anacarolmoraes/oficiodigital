from django import forms
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from tenants.models import Tenant
from .models import Template


class TemplateForm(forms.ModelForm):
    """Form for creating and updating message templates."""
    class Meta:
        model = Template
        fields = ['name', 'subject', 'body_text', 'body_html']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'body_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'body_html': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
        }
        help_texts = {
            'body_html': 'Opcional. Use HTML para formatar o conteúdo de emails.',
        }


class TemplateListView(LoginRequiredMixin, ListView):
    """
    View to list message templates for the current user's tenants.
    
    Shows all templates from tenants the user is a member of.
    """
    model = Template
    template_name = 'templates_app/template_list.html'
    context_object_name = 'templates'
    paginate_by = 20
    
    def get_queryset(self):
        """Filter templates based on the user's tenants."""
        user = self.request.user
        
        # Get all tenants the user is a member of
        user_tenants = Tenant.objects.filter(memberships__user=user)
        
        # Filter templates by user's tenants
        queryset = Template.objects.filter(tenant__in=user_tenants)
        
        # Apply search if provided
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                models.Q(name__icontains=search) | 
                models.Q(subject__icontains=search) | 
                models.Q(body_text__icontains=search)
            )
        
        return queryset.order_by('name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Modelos de Mensagem'
        context['search'] = self.request.GET.get('search', '')
        return context


class TemplateDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """
    View to display template details.
    
    Ensures that the template belongs to one of the user's tenants.
    """
    model = Template
    template_name = 'templates_app/template_detail.html'
    context_object_name = 'template'
    
    def test_func(self):
        """Check if the template belongs to one of the user's tenants."""
        template = self.get_object()
        user_tenants = Tenant.objects.filter(memberships__user=self.request.user)
        return template.tenant in user_tenants
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.name
        return context


class TemplateCreateView(LoginRequiredMixin, CreateView):
    """
    View to create a new message template.
    
    Assigns the tenant from request.tenant or the user's first membership.
    Sets created_by to the current user.
    """
    model = Template
    form_class = TemplateForm
    template_name = 'templates_app/template_form.html'
    success_url = reverse_lazy('templates:list')
    
    def form_valid(self, form):
        """Set the tenant and created_by fields."""
        # Create template but don't save yet
        template = form.save(commit=False)
        
        # Set created_by to current user
        template.created_by = self.request.user
        
        # Set the tenant from request.tenant if available, otherwise use user's first membership
        if hasattr(self.request, 'tenant') and self.request.tenant:
            template.tenant = self.request.tenant
        else:
            # Get the user's first membership's tenant
            user_membership = self.request.user.memberships.first()
            if user_membership:
                template.tenant = user_membership.tenant
            else:
                # No tenant found - redirect with error
                messages.error(self.request, 'Você não possui uma organização. Por favor, crie ou junte-se a uma organização primeiro.')
                return redirect('tenants:list')
        
        # Save the template
        template.save()
        
        messages.success(self.request, f'Modelo "{template.name}" criado com sucesso!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Novo Modelo'
        return context


class TemplateUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View to update an existing message template.
    
    Ensures that the template belongs to one of the user's tenants.
    Sets updated_by to the current user.
    """
    model = Template
    form_class = TemplateForm
    template_name = 'templates_app/template_form.html'
    
    def test_func(self):
        """Check if the template belongs to one of the user's tenants."""
        template = self.get_object()
        user_tenants = Tenant.objects.filter(memberships__user=self.request.user)
        return template.tenant in user_tenants
    
    def get_success_url(self):
        """Redirect to the template detail page after successful update."""
        return reverse_lazy('templates:detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        """Set updated_by and show success message after updating the template."""
        template = form.save(commit=False)
        template.updated_by = self.request.user
        template.save()
        
        messages.success(self.request, f'Modelo "{template.name}" atualizado com sucesso!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Editar {self.object.name}'
        return context


class TemplateDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View to delete a message template.
    
    Ensures that the template belongs to one of the user's tenants.
    """
    model = Template
    template_name = 'templates_app/template_confirm_delete.html'
    success_url = reverse_lazy('templates:list')
    
    def test_func(self):
        """Check if the template belongs to one of the user's tenants."""
        template = self.get_object()
        user_tenants = Tenant.objects.filter(memberships__user=self.request.user)
        return template.tenant in user_tenants
    
    def delete(self, request, *args, **kwargs):
        """Show success message after deleting the template."""
        template = self.get_object()
        messages.success(request, f'Modelo "{template.name}" excluído com sucesso!')
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Excluir {self.object.name}'
        return context
