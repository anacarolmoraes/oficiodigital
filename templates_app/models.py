from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from tenants.models import TenantAwareModel


class Template(TenantAwareModel):
    """
    Template model for reusable message templates.
    
    Templates can be used to quickly create new messages with predefined
    content. Each template belongs to a tenant and has a unique name
    within that tenant.
    """
    name = models.CharField(
        _('nome'),
        max_length=255,
        help_text=_('Nome do modelo de mensagem')
    )
    subject = models.CharField(
        _('assunto'),
        max_length=255,
        help_text=_('Assunto padrão para mensagens criadas a partir deste modelo')
    )
    body_text = models.TextField(
        _('corpo em texto'),
        help_text=_('Conteúdo em texto plano do modelo')
    )
    body_html = models.TextField(
        _('corpo em HTML'),
        blank=True,
        null=True,
        help_text=_('Conteúdo em HTML do modelo (opcional, para emails)')
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_templates',
        verbose_name=_('criado por'),
        help_text=_('Usuário que criou este modelo')
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='updated_templates',
        verbose_name=_('atualizado por'),
        null=True,
        blank=True,
        help_text=_('Usuário que atualizou este modelo pela última vez')
    )
    
    class Meta:
        verbose_name = _('modelo')
        verbose_name_plural = _('modelos')
        ordering = ['name']
        unique_together = ('tenant', 'name')
    
    def __str__(self):
        return self.name
