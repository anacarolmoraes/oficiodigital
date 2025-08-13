from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from tenants.models import TenantAwareModel


class Contact(TenantAwareModel):
    """
    Contact model representing a person or organization that can receive messages.
    
    Each contact belongs to a tenant and has basic information like name,
    email, and phone number. Contacts can be used as recipients for messages.
    """
    name = models.CharField(
        _('nome'),
        max_length=255,
        blank=True,
        help_text=_('Nome do contato')
    )
    email = models.EmailField(
        _('email'),
        blank=True,
        null=True,
        help_text=_('Email do contato')
    )
    phone = models.CharField(
        _('telefone'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Número de telefone com código do país (ex: +5511999999999)')
    )
    notes = models.TextField(
        _('observações'),
        blank=True,
        help_text=_('Observações adicionais sobre o contato')
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='contacts',
        verbose_name=_('criado por'),
        help_text=_('Usuário que criou o contato')
    )
    
    class Meta:
        verbose_name = _('contato')
        verbose_name_plural = _('contatos')
        ordering = ['name', 'email']
        unique_together = [
            ('tenant', 'email'),
            ('tenant', 'phone')
        ]
    
    def __str__(self):
        """Return the name or email/phone as a fallback."""
        if self.name:
            return self.name
        elif self.email:
            return self.email
        elif self.phone:
            return self.phone
        return _('Contato sem identificação')
    
    def clean(self):
        """
        Validate that at least one contact method is provided.
        """
        super().clean()
        if not self.email and not self.phone:
            from django.core.exceptions import ValidationError
            raise ValidationError(_('Pelo menos um método de contato (email ou telefone) deve ser fornecido.'))
