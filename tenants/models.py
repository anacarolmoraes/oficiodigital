from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


class Tenant(models.Model):
    """
    Tenant model representing an organization in the multi-tenant system.
    
    Each tenant has its own subdomain (e.g., {tenant-slug}.oficiodigital.com.br)
    and can have multiple users associated with it through memberships.
    """
    name = models.CharField(
        _('nome'),
        max_length=255,
        help_text=_('Nome da organização')
    )
    slug = models.SlugField(
        _('slug'),
        max_length=100,
        unique=True,
        help_text=_('Identificador único usado nas URLs')
    )
    subdomain = models.CharField(
        _('subdomínio'),
        max_length=100,
        unique=True,
        help_text=_('Subdomínio usado para acessar a organização (ex: {subdominio}.oficiodigital.com.br)')
    )
    owner = models.ForeignKey(
        'accounts.User',
        verbose_name=_('proprietário'),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_tenants',
        help_text=_('Usuário proprietário da organização')
    )
    is_active = models.BooleanField(
        _('ativo'),
        default=True,
        help_text=_('Indica se a organização está ativa')
    )
    created_at = models.DateTimeField(
        _('criado em'),
        auto_now_add=True,
        help_text=_('Data e hora de criação')
    )
    updated_at = models.DateTimeField(
        _('atualizado em'),
        auto_now=True,
        help_text=_('Data e hora da última atualização')
    )
    
    class Meta:
        verbose_name = _('organização')
        verbose_name_plural = _('organizações')
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.subdomain:
            self.subdomain = slugify(self.name)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('tenants:detail', kwargs={'slug': self.slug})


class Membership(models.Model):
    """
    Membership model linking users to tenants with specific roles.
    
    This implements the many-to-many relationship between users and tenants,
    with an additional role field to specify the user's permissions within the tenant.
    """
    # Role choices as constants
    ROLE_OWNER = 'owner'
    ROLE_ADMIN = 'admin'
    ROLE_OPERATOR = 'operator'
    ROLE_AUDITOR = 'auditor'
    
    ROLE_CHOICES = [
        (ROLE_OWNER, _('Proprietário')),
        (ROLE_ADMIN, _('Administrador')),
        (ROLE_OPERATOR, _('Operador')),
        (ROLE_AUDITOR, _('Auditor')),
    ]
    
    user = models.ForeignKey(
        'accounts.User',
        verbose_name=_('usuário'),
        on_delete=models.CASCADE,
        related_name='memberships',
        help_text=_('Usuário membro da organização')
    )
    tenant = models.ForeignKey(
        'tenants.Tenant',
        verbose_name=_('organização'),
        on_delete=models.CASCADE,
        related_name='memberships',
        help_text=_('Organização à qual o usuário pertence')
    )
    role = models.CharField(
        _('função'),
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_OPERATOR,
        help_text=_('Função do usuário na organização')
    )
    created_at = models.DateTimeField(
        _('criado em'),
        auto_now_add=True,
        help_text=_('Data e hora de criação')
    )
    updated_at = models.DateTimeField(
        _('atualizado em'),
        auto_now=True,
        help_text=_('Data e hora da última atualização')
    )
    
    class Meta:
        verbose_name = _('associação')
        verbose_name_plural = _('associações')
        unique_together = ('user', 'tenant')
        ordering = ['tenant__name', 'user__email']
    
    def __str__(self):
        return f"{self.user.email} - {self.tenant.name} ({self.get_role_display()})"


class TenantAwareModel(models.Model):
    """
    Abstract base model for all models that are specific to a tenant.
    
    This model should be inherited by all models that need to be associated with a tenant.
    It automatically adds tenant, created_at, and updated_at fields.
    """
    tenant = models.ForeignKey(
        'tenants.Tenant',
        verbose_name=_('organização'),
        on_delete=models.CASCADE,
        help_text=_('Organização à qual este registro pertence')
    )
    created_at = models.DateTimeField(
        _('criado em'),
        auto_now_add=True,
        help_text=_('Data e hora de criação')
    )
    updated_at = models.DateTimeField(
        _('atualizado em'),
        auto_now=True,
        help_text=_('Data e hora da última atualização')
    )
    
    class Meta:
        abstract = True
        ordering = ['-created_at']
