from django.db import models
from django.utils.translation import gettext_lazy as _

from tenants.models import TenantAwareModel


class Plan(models.Model):
    """
    Plan model representing a subscription plan.
    
    Each plan has a name, price, and quota for messages.
    """
    name = models.CharField(
        _('nome'),
        max_length=100,
        help_text=_('Nome do plano')
    )
    price_cents = models.PositiveIntegerField(
        _('preço em centavos'),
        help_text=_('Preço mensal do plano em centavos')
    )
    monthly_quota_messages = models.PositiveIntegerField(
        _('cota mensal de mensagens'),
        help_text=_('Número de mensagens incluídas no plano por mês')
    )
    description = models.TextField(
        _('descrição'),
        blank=True,
        help_text=_('Descrição detalhada do plano')
    )
    is_active = models.BooleanField(
        _('ativo'),
        default=True,
        help_text=_('Indica se o plano está disponível para novos assinantes')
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
        verbose_name = _('plano')
        verbose_name_plural = _('planos')
        ordering = ['price_cents']
    
    def __str__(self):
        return f"{self.name} (R$ {self.price_cents/100:.2f})"
    
    @property
    def price_display(self):
        """Return the price formatted in BRL."""
        return f"R$ {self.price_cents/100:.2f}"


class Subscription(TenantAwareModel):
    """
    Subscription model representing a tenant's subscription to a plan.
    
    Each subscription links a tenant to a plan with start and end dates.
    """
    tenant = models.OneToOneField(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='subscription',
        verbose_name=_('organização'),
        help_text=_('Organização associada a esta assinatura')
    )
    plan = models.ForeignKey(
        'Plan',
        on_delete=models.PROTECT,
        related_name='subscriptions',
        verbose_name=_('plano'),
        help_text=_('Plano assinado')
    )
    started_at = models.DateTimeField(
        _('iniciado em'),
        help_text=_('Data e hora de início da assinatura')
    )
    ends_at = models.DateTimeField(
        _('termina em'),
        null=True,
        blank=True,
        help_text=_('Data e hora de término da assinatura')
    )
    is_active = models.BooleanField(
        _('ativo'),
        default=True,
        help_text=_('Indica se a assinatura está ativa')
    )
    
    class Meta:
        verbose_name = _('assinatura')
        verbose_name_plural = _('assinaturas')
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.tenant.name} - {self.plan.name}"
    
    @property
    def is_expired(self):
        """Check if the subscription has expired."""
        from django.utils import timezone
        return self.ends_at and self.ends_at < timezone.now()


class UsageEvent(TenantAwareModel):
    """
    UsageEvent model for tracking tenant resource usage.
    
    Records usage events like sent messages to track quota consumption.
    """
    # Event type choices
    TYPE_MESSAGE_SENT = 'message_sent'
    TYPE_SMS_SENT = 'sms_sent'
    TYPE_WHATSAPP_SENT = 'whatsapp_sent'
    
    TYPE_CHOICES = [
        (TYPE_MESSAGE_SENT, _('Mensagem enviada')),
        (TYPE_SMS_SENT, _('SMS enviado')),
        (TYPE_WHATSAPP_SENT, _('WhatsApp enviado')),
    ]
    
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='usage_events',
        verbose_name=_('organização'),
        help_text=_('Organização associada a este evento de uso')
    )
    type = models.CharField(
        _('tipo'),
        max_length=20,
        choices=TYPE_CHOICES,
        help_text=_('Tipo do evento de uso')
    )
    quantity = models.PositiveIntegerField(
        _('quantidade'),
        default=1,
        help_text=_('Quantidade de recursos usados neste evento')
    )
    occurred_at = models.DateTimeField(
        _('ocorrido em'),
        help_text=_('Data e hora em que o evento ocorreu')
    )
    reference_id = models.CharField(
        _('ID de referência'),
        max_length=255,
        blank=True,
        help_text=_('Identificador do objeto relacionado ao evento (ex: ID da mensagem)')
    )
    
    class Meta:
        verbose_name = _('evento de uso')
        verbose_name_plural = _('eventos de uso')
        ordering = ['-occurred_at']
        indexes = [
            models.Index(fields=['tenant', 'type', 'occurred_at']),
        ]
    
    def __str__(self):
        return f"{self.tenant.name} - {self.get_type_display()} - {self.occurred_at.strftime('%d/%m/%Y %H:%M')}"


class Invoice(TenantAwareModel):
    """
    Invoice model for billing tenants.
    
    Records monthly invoices for tenant subscriptions.
    """
    # Status choices
    STATUS_PENDING = 'pending'
    STATUS_PAID = 'paid'
    STATUS_OVERDUE = 'overdue'
    STATUS_CANCELED = 'canceled'
    
    STATUS_CHOICES = [
        (STATUS_PENDING, _('Pendente')),
        (STATUS_PAID, _('Paga')),
        (STATUS_OVERDUE, _('Vencida')),
        (STATUS_CANCELED, _('Cancelada')),
    ]
    
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='invoices',
        verbose_name=_('organização'),
        help_text=_('Organização associada a esta fatura')
    )
    subscription = models.ForeignKey(
        'Subscription',
        on_delete=models.SET_NULL,
        null=True,
        related_name='invoices',
        verbose_name=_('assinatura'),
        help_text=_('Assinatura associada a esta fatura')
    )
    amount_cents = models.PositiveIntegerField(
        _('valor em centavos'),
        help_text=_('Valor total da fatura em centavos')
    )
    status = models.CharField(
        _('status'),
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        help_text=_('Status atual da fatura')
    )
    due_date = models.DateField(
        _('data de vencimento'),
        help_text=_('Data de vencimento da fatura')
    )
    paid_at = models.DateTimeField(
        _('pago em'),
        null=True,
        blank=True,
        help_text=_('Data e hora em que a fatura foi paga')
    )
    period_start = models.DateField(
        _('início do período'),
        help_text=_('Data de início do período cobrado')
    )
    period_end = models.DateField(
        _('fim do período'),
        help_text=_('Data de fim do período cobrado')
    )
    
    class Meta:
        verbose_name = _('fatura')
        verbose_name_plural = _('faturas')
        ordering = ['-due_date']
    
    def __str__(self):
        return f"{self.tenant.name} - {self.due_date.strftime('%m/%Y')} - {self.get_status_display()}"
    
    @property
    def amount_display(self):
        """Return the amount formatted in BRL."""
        return f"R$ {self.amount_cents/100:.2f}"
