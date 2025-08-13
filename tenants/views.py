from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.forms import ModelForm

from .models import Tenant, Membership


class TenantForm(ModelForm):
    """Form for creating and updating Tenant objects."""
    class Meta:
        model = Tenant
        fields = ['name', 'subdomain']
        help_texts = {
            'subdomain': 'Este será o subdomínio usado para acessar sua organização: '
                         '{subdomain}.oficiodigital.com.br'
        }


class MembershipForm(ModelForm):
    """Form for creating and updating Membership objects."""
    class Meta:
        model = Membership
        fields = ['user', 'role']


class TenantListView(LoginRequiredMixin, ListView):
    """
    View to list tenants for the current user.
    
    Staff users see all tenants, while regular users only see tenants
    they are members of.
    """
    model = Tenant
    template_name = 'tenants/tenant_list.html'
    context_object_name = 'tenants'
    
    def get_queryset(self):
        """
        Filter tenants based on user permissions.
        Staff users see all tenants, others only see their memberships.
        """
        if self.request.user.is_staff:
            return Tenant.objects.all()
        return Tenant.objects.filter(memberships__user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Minhas Organizações'
        return context


class TenantDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """
    View to display tenant details.
    
    Only members of the tenant or staff users can view tenant details.
    """
    model = Tenant
    template_name = 'tenants/tenant_detail.html'
    context_object_name = 'tenant'
    
    def test_func(self):
        """Check if user has permission to view this tenant."""
        tenant = self.get_object()
        return (
            self.request.user.is_staff or
            tenant.memberships.filter(user=self.request.user).exists()
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.name
        context['is_owner_or_admin'] = self.object.memberships.filter(
            user=self.request.user,
            role__in=[Membership.ROLE_OWNER, Membership.ROLE_ADMIN]
        ).exists()
        return context


class TenantCreateView(LoginRequiredMixin, CreateView):
    """
    View to create a new tenant.
    
    Any authenticated user can create a tenant. The user who creates
    the tenant is automatically assigned as the owner.
    """
    model = Tenant
    form_class = TenantForm
    template_name = 'tenants/tenant_form.html'
    
    def form_valid(self, form):
        """Set the current user as the owner and create initial membership."""
        response = super().form_valid(form)
        tenant = self.object
        tenant.owner = self.request.user
        tenant.save()
        
        # Create membership for the owner
        Membership.objects.create(
            user=self.request.user,
            tenant=tenant,
            role=Membership.ROLE_OWNER
        )
        
        messages.success(
            self.request,
            f'Organização "{tenant.name}" criada com sucesso!'
        )
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Criar Organização'
        return context


class TenantUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View to update a tenant.
    
    Only the owner or admins of the tenant can update it.
    """
    model = Tenant
    form_class = TenantForm
    template_name = 'tenants/tenant_form.html'
    
    def test_func(self):
        """Check if user has permission to update this tenant."""
        tenant = self.get_object()
        return (
            self.request.user == tenant.owner or
            tenant.memberships.filter(
                user=self.request.user,
                role=Membership.ROLE_ADMIN
            ).exists()
        )
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Organização "{self.object.name}" atualizada com sucesso!'
        )
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Editar {self.object.name}'
        return context


class TenantDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View to delete a tenant.
    
    Only the owner of the tenant can delete it.
    """
    model = Tenant
    template_name = 'tenants/tenant_confirm_delete.html'
    success_url = reverse_lazy('tenants:list')
    
    def test_func(self):
        """Check if user has permission to delete this tenant."""
        tenant = self.get_object()
        return self.request.user == tenant.owner
    
    def delete(self, request, *args, **kwargs):
        tenant = self.get_object()
        messages.success(
            self.request,
            f'Organização "{tenant.name}" excluída com sucesso!'
        )
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Excluir {self.object.name}'
        return context


class MembershipListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """
    View to list members of a tenant.
    
    Only members of the tenant can view the list of members.
    """
    model = Membership
    template_name = 'tenants/membership_list.html'
    context_object_name = 'memberships'
    
    def setup(self, request, *args, **kwargs):
        """Set up the view with the tenant."""
        super().setup(request, *args, **kwargs)
        self.tenant = get_object_or_404(Tenant, slug=kwargs['slug'])
    
    def test_func(self):
        """Check if user has permission to view members of this tenant."""
        return (
            self.request.user.is_staff or
            self.tenant.memberships.filter(user=self.request.user).exists()
        )
    
    def get_queryset(self):
        """Filter memberships for the current tenant."""
        return Membership.objects.filter(tenant=self.tenant)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tenant'] = self.tenant
        context['title'] = f'Membros de {self.tenant.name}'
        context['is_owner_or_admin'] = self.tenant.memberships.filter(
            user=self.request.user,
            role__in=[Membership.ROLE_OWNER, Membership.ROLE_ADMIN]
        ).exists()
        return context


class MembershipCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """
    View to add a member to a tenant.
    
    Only the owner or admins of the tenant can add members.
    """
    model = Membership
    form_class = MembershipForm
    template_name = 'tenants/membership_form.html'
    
    def setup(self, request, *args, **kwargs):
        """Set up the view with the tenant."""
        super().setup(request, *args, **kwargs)
        self.tenant = get_object_or_404(Tenant, slug=kwargs['slug'])
    
    def test_func(self):
        """Check if user has permission to add members to this tenant."""
        return (
            self.request.user == self.tenant.owner or
            self.tenant.memberships.filter(
                user=self.request.user,
                role=Membership.ROLE_ADMIN
            ).exists()
        )
    
    def form_valid(self, form):
        """Set the tenant for the new membership."""
        form.instance.tenant = self.tenant
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'{form.instance.user.get_full_name()} adicionado como '
            f'{form.instance.get_role_display()} em {self.tenant.name}!'
        )
        return response
    
    def get_success_url(self):
        """Redirect to the membership list for this tenant."""
        return reverse('tenants:members', kwargs={'slug': self.tenant.slug})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tenant'] = self.tenant
        context['title'] = f'Adicionar Membro a {self.tenant.name}'
        return context


class MembershipUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View to update a member's role in a tenant.
    
    Only the owner or admins of the tenant can update member roles.
    The owner's role cannot be changed, and admins cannot change other admins' roles.
    """
    model = Membership
    form_class = MembershipForm
    template_name = 'tenants/membership_form.html'
    
    def setup(self, request, *args, **kwargs):
        """Set up the view with the tenant."""
        super().setup(request, *args, **kwargs)
        self.tenant = get_object_or_404(Tenant, slug=kwargs['slug'])
    
    def test_func(self):
        """Check if user has permission to update this membership."""
        membership = self.get_object()
        
        # Cannot update if not owner or admin
        if not (
            self.request.user == self.tenant.owner or
            self.tenant.memberships.filter(
                user=self.request.user,
                role=Membership.ROLE_ADMIN
            ).exists()
        ):
            return False
        
        # Cannot update the owner's membership
        if membership.role == Membership.ROLE_OWNER:
            return False
        
        # Admins cannot update other admins
        if (
            membership.role == Membership.ROLE_ADMIN and
            self.request.user != self.tenant.owner
        ):
            return False
        
        return True
    
    def get_success_url(self):
        """Redirect to the membership list for this tenant."""
        return reverse('tenants:members', kwargs={'slug': self.tenant.slug})
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Função de {self.object.user.get_full_name()} atualizada para '
            f'{self.object.get_role_display()} em {self.tenant.name}!'
        )
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tenant'] = self.tenant
        context['title'] = f'Editar Membro em {self.tenant.name}'
        return context


class MembershipDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View to remove a member from a tenant.
    
    Only the owner or admins of the tenant can remove members.
    The owner cannot be removed, and admins cannot remove other admins.
    Users can also remove themselves (leave the tenant).
    """
    model = Membership
    template_name = 'tenants/membership_confirm_delete.html'
    
    def setup(self, request, *args, **kwargs):
        """Set up the view with the tenant."""
        super().setup(request, *args, **kwargs)
        self.tenant = get_object_or_404(Tenant, slug=kwargs['slug'])
    
    def test_func(self):
        """Check if user has permission to delete this membership."""
        membership = self.get_object()
        
        # Users can remove themselves
        if membership.user == self.request.user:
            # But the owner cannot leave
            return membership.role != Membership.ROLE_OWNER
        
        # Cannot remove if not owner or admin
        if not (
            self.request.user == self.tenant.owner or
            self.tenant.memberships.filter(
                user=self.request.user,
                role=Membership.ROLE_ADMIN
            ).exists()
        ):
            return False
        
        # Cannot remove the owner
        if membership.role == Membership.ROLE_OWNER:
            return False
        
        # Admins cannot remove other admins
        if (
            membership.role == Membership.ROLE_ADMIN and
            self.request.user != self.tenant.owner
        ):
            return False
        
        return True
    
    def get_success_url(self):
        """
        Redirect to the membership list for this tenant,
        or to the tenant list if the user removed themselves.
        """
        if self.object.user == self.request.user:
            return reverse('tenants:list')
        return reverse('tenants:members', kwargs={'slug': self.tenant.slug})
    
    def delete(self, request, *args, **kwargs):
        membership = self.get_object()
        user_name = membership.user.get_full_name()
        is_self = membership.user == self.request.user
        
        response = super().delete(request, *args, **kwargs)
        
        if is_self:
            messages.success(
                self.request,
                f'Você saiu da organização {self.tenant.name}.'
            )
        else:
            messages.success(
                self.request,
                f'{user_name} removido de {self.tenant.name}!'
            )
        
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tenant'] = self.tenant
        
        if self.object.user == self.request.user:
            context['title'] = f'Sair de {self.tenant.name}'
        else:
            context['title'] = f'Remover Membro de {self.tenant.name}'
        
        return context
