import hashlib
import json
import uuid
from datetime import datetime

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from tenants.models import TenantAwareModel


class Message(TenantAwareModel):
    """
    Message model representing a certified message sent via email, SMS, or WhatsApp.
    
    Each message has a unique ID, sender, recipient information, content, and
    status tracking. Messages can be tagged and have attachments.
    """
    # Channel choices
    CHANNEL_EMAIL = 'email'
    CHANNEL_SMS = 'sms'
    CHANNEL_WHATSAPP = 'whatsapp'
    
    CHANNEL_CHOICES = [
        (CHANNEL_EMAIL, _('Email')),
        (CHANNEL_SMS, _('SMS')),
        (CHANNEL_WHATSAPP, _('WhatsApp')),
    ]
    
    # Status choices
    STATUS_DRAFT = 'draft'
    STATUS_QUEUED = 'queued'
    STATUS_SENT = 'sent'
    STATUS_DELIVERED = 'delivered'
    STATUS_READ = 'read'
    STATUS_FAILED = 'failed'
    
    STATUS_CHOICES = [
        (STATUS_DRAFT, _('Rascunho')),
        (STATUS_QUEUED, _('Na fila')),
        (STATUS_SENT, _('Enviado')),
        (STATUS_DELIVERED, _('Entregue')),
        (STATUS_READ, _('Lido')),
        (STATUS_FAILED, _('Falhou')),
    ]
    
    # Fields
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_('Identificador único da mensagem')
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='sent_messages',
        help_text=_('Usuário que enviou a mensagem')
    )
    to_email = models.EmailField(
        _('email do destinatário'),
        blank=True,
        null=True,
        help_text=_('Email do destinatário')
    )
    to_phone = models.CharField(
        _('telefone do destinatário'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Número de telefone do destinatário com código do país (ex: +5511999999999)')
    )
    subject = models.CharField(
        _('assunto'),
        max_length=255,
        help_text=_('Assunto da mensagem')
    )
    body_text = models.TextField(
        _('corpo em texto'),
        help_text=_('Conteúdo da mensagem em formato texto')
    )
    body_html = models.TextField(
        _('corpo em HTML'),
        blank=True,
        null=True,
        help_text=_('Conteúdo da mensagem em formato HTML (para email)')
    )
    channel = models.CharField(
        _('canal'),
        max_length=10,
        choices=CHANNEL_CHOICES,
        default=CHANNEL_EMAIL,
        help_text=_('Canal de envio da mensagem')
    )
    status = models.CharField(
        _('status'),
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFT,
        help_text=_('Status atual da mensagem')
    )
    content_hash = models.CharField(
        _('hash do conteúdo'),
        max_length=64,
        blank=True,
        help_text=_('Hash SHA-256 do conteúdo da mensagem para verificação de integridade')
    )
    signed_at = models.DateTimeField(
        _('assinado em'),
        null=True,
        blank=True,
        help_text=_('Data e hora em que a mensagem foi assinada digitalmente')
    )
    receipt_pdf = models.FileField(
        _('comprovante PDF'),
        upload_to='receipts/%Y/%m/%d/',
        null=True,
        blank=True,
        help_text=_('Arquivo PDF do comprovante de envio/recebimento')
    )
    metadata = models.JSONField(
        _('metadados'),
        default=dict,
        blank=True,
        help_text=_('Metadados adicionais da mensagem em formato JSON')
    )
    sent_at = models.DateTimeField(
        _('enviado em'),
        null=True,
        blank=True,
        help_text=_('Data e hora em que a mensagem foi enviada')
    )
    delivered_at = models.DateTimeField(
        _('entregue em'),
        null=True,
        blank=True,
        help_text=_('Data e hora em que a mensagem foi entregue')
    )
    read_at = models.DateTimeField(
        _('lido em'),
        null=True,
        blank=True,
        help_text=_('Data e hora em que a mensagem foi lida')
    )
    tags = models.ManyToManyField(
        'Tag',
        blank=True,
        related_name='messages',
        help_text=_('Tags associadas a esta mensagem')
    )
    
    class Meta:
        verbose_name = _('mensagem')
        verbose_name_plural = _('mensagens')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['channel']),
            models.Index(fields=['status']),
            models.Index(fields=['sent_at']),
            models.Index(fields=['delivered_at']),
            models.Index(fields=['read_at']),
        ]
    
    def __str__(self):
        recipient = self.to_email or self.to_phone or 'Sem destinatário'
        return f"{self.subject} - {recipient} ({self.get_status_display()})"
    
    def save(self, *args, **kwargs):
        # Compute content hash if not already set
        if not self.content_hash:
            self.compute_content_hash()
        
        # Update status timestamps
        now = timezone.now()
        if self.status == self.STATUS_SENT and not self.sent_at:
            self.sent_at = now
        elif self.status == self.STATUS_DELIVERED and not self.delivered_at:
            self.delivered_at = now
        elif self.status == self.STATUS_READ and not self.read_at:
            self.read_at = now
        
        super().save(*args, **kwargs)
    
    def compute_content_hash(self):
        """
        Compute a SHA-256 hash of the message content for integrity verification.
        
        The hash includes the subject, body, recipient, and sender to ensure
        that any change to these fields will result in a different hash.
        """
        content = {
            'subject': self.subject,
            'body_text': self.body_text,
            'body_html': self.body_html,
            'to_email': self.to_email,
            'to_phone': self.to_phone,
            'sender_id': str(self.sender_id),
            'timestamp': datetime.now().isoformat()
        }
        
        # Convert to stable JSON string (sorted keys)
        content_json = json.dumps(content, sort_keys=True)
        
        # Compute SHA-256 hash
        hash_obj = hashlib.sha256(content_json.encode())
        self.content_hash = hash_obj.hexdigest()
    
    def add_status_event(self, event_type, payload=None):
        """
        Add a status event to this message.
        
        Args:
            event_type (str): Type of the event
            payload (dict, optional): Additional data for the event
        
        Returns:
            MessageStatusEvent: The created status event
        """
        return MessageStatusEvent.objects.create(
            message=self,
            tenant=self.tenant,
            event_type=event_type,
            payload=payload or {}
        )


class MessageStatusEvent(TenantAwareModel):
    """
    Status event for a message.
    
    Tracks status changes and events related to a message, such as
    sending, delivery, reading, or errors.
    """
    # Event type choices
    EVENT_QUEUED = 'queued'
    EVENT_SENT = 'sent'
    EVENT_DELIVERED = 'delivered'
    EVENT_READ = 'read'
    EVENT_FAILED = 'failed'
    EVENT_BOUNCED = 'bounced'
    EVENT_COMPLAINED = 'complained'
    EVENT_OPENED = 'opened'
    EVENT_CLICKED = 'clicked'
    
    EVENT_TYPE_CHOICES = [
        (EVENT_QUEUED, _('Enfileirado')),
        (EVENT_SENT, _('Enviado')),
        (EVENT_DELIVERED, _('Entregue')),
        (EVENT_READ, _('Lido')),
        (EVENT_FAILED, _('Falhou')),
        (EVENT_BOUNCED, _('Devolvido')),
        (EVENT_COMPLAINED, _('Reclamação')),
        (EVENT_OPENED, _('Aberto')),
        (EVENT_CLICKED, _('Clicado')),
    ]
    
    # Fields
    message = models.ForeignKey(
        'Message',
        on_delete=models.CASCADE,
        related_name='status_events',
        help_text=_('Mensagem associada a este evento')
    )
    event_type = models.CharField(
        _('tipo de evento'),
        max_length=20,
        choices=EVENT_TYPE_CHOICES,
        help_text=_('Tipo do evento de status')
    )
    payload = models.JSONField(
        _('dados'),
        default=dict,
        blank=True,
        help_text=_('Dados adicionais do evento em formato JSON')
    )
    
    class Meta:
        verbose_name = _('evento de status')
        verbose_name_plural = _('eventos de status')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['event_type']),
            models.Index(fields=['message', 'event_type']),
        ]
    
    def __str__(self):
        return f"{self.message.subject} - {self.get_event_type_display()} ({self.created_at.strftime('%d/%m/%Y %H:%M')})"
    
    def save(self, *args, **kwargs):
        # Create the event
        super().save(*args, **kwargs)
        
        # Update the message status based on the event type
        message = self.message
        status_mapping = {
            self.EVENT_QUEUED: Message.STATUS_QUEUED,
            self.EVENT_SENT: Message.STATUS_SENT,
            self.EVENT_DELIVERED: Message.STATUS_DELIVERED,
            self.EVENT_READ: Message.STATUS_READ,
            self.EVENT_FAILED: Message.STATUS_FAILED,
        }
        
        # Only update if the new status is in our mapping
        if self.event_type in status_mapping:
            new_status = status_mapping[self.event_type]
            
            # Only update if the new status is different or more advanced
            status_priority = {
                Message.STATUS_DRAFT: 0,
                Message.STATUS_QUEUED: 1,
                Message.STATUS_SENT: 2,
                Message.STATUS_DELIVERED: 3,
                Message.STATUS_READ: 4,
                Message.STATUS_FAILED: 5,  # Failed is a terminal state
            }
            
            current_priority = status_priority.get(message.status, 0)
            new_priority = status_priority.get(new_status, 0)
            
            # Update if new status has higher priority (except don't override FAILED)
            if message.status != Message.STATUS_FAILED and new_priority > current_priority:
                message.status = new_status
                message.save(update_fields=['status'])


class Tag(TenantAwareModel):
    """
    Tag model for categorizing messages.
    
    Tags can be applied to messages to help with organization and filtering.
    """
    name = models.CharField(
        _('nome'),
        max_length=50,
        help_text=_('Nome da tag')
    )
    color = models.CharField(
        _('cor'),
        max_length=7,
        default='#3B82F6',
        help_text=_('Cor da tag em formato hexadecimal (ex: #3B82F6)')
    )
    
    class Meta:
        verbose_name = _('tag')
        verbose_name_plural = _('tags')
        ordering = ['name']
        unique_together = ('tenant', 'name')
    
    def __str__(self):
        return self.name


class Attachment(TenantAwareModel):
    """
    Attachment model for files attached to messages.
    
    Stores files uploaded by users to be sent with messages.
    """
    message = models.ForeignKey(
        'Message',
        on_delete=models.CASCADE,
        related_name='attachments',
        help_text=_('Mensagem à qual este anexo pertence')
    )
    file = models.FileField(
        _('arquivo'),
        upload_to='attachments/%Y/%m/%d/',
        help_text=_('Arquivo anexado')
    )
    filename = models.CharField(
        _('nome do arquivo'),
        max_length=255,
        help_text=_('Nome original do arquivo')
    )
    size = models.PositiveIntegerField(
        _('tamanho'),
        help_text=_('Tamanho do arquivo em bytes')
    )
    content_type = models.CharField(
        _('tipo de conteúdo'),
        max_length=100,
        help_text=_('Tipo MIME do conteúdo do arquivo')
    )
    
    class Meta:
        verbose_name = _('anexo')
        verbose_name_plural = _('anexos')
        ordering = ['filename']
    
    def __str__(self):
        return f"{self.filename} ({self.message.subject})"
    
    def save(self, *args, **kwargs):
        # Set filename and size if not already set
        if not self.filename and self.file:
            self.filename = self.file.name.split('/')[-1]
        
        if not self.size and self.file:
            self.size = self.file.size
        
        super().save(*args, **kwargs)
