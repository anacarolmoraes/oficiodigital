from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.utils import timezone
from datetime import timedelta

from .models import Plan, Subscription, Invoice, UsageEvent


class BillingSummaryView(LoginRequiredMixin, TemplateView):
    """
    View to display a summary of the tenant's billing information.
    
    Shows the current subscription, usage statistics, and recent invoices.
    For MVP, this shows placeholder data.
    """
    template_name = 'billing/summary.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get the user's tenant
        user = self.request.user
        
        # For MVP, we'll use placeholder data
        # In a real implementation, we would get this from the database
        
        # Mock current plan data
        context['current_plan'] = {
            'name': 'Plano Profissional',
            'price': 'R$ 99,90',
            'renewal_date': (timezone.now() + timedelta(days=15)).strftime('%d/%m/%Y'),
            'status': 'Ativo',
        }
        
        # Mock usage statistics
        context['usage'] = {
            'messages_sent': 42,
            'messages_quota': 100,
            'messages_percent': 42,
            'sms_sent': 15,
            'sms_quota': 50,
            'sms_percent': 30,
            'whatsapp_sent': 8,
            'whatsapp_quota': 20,
            'whatsapp_percent': 40,
        }
        
        # Mock recent invoices
        context['recent_invoices'] = [
            {
                'id': 1,
                'period': 'Agosto/2025',
                'amount': 'R$ 99,90',
                'status': 'Paga',
                'due_date': '05/08/2025',
                'paid_date': '03/08/2025',
            },
            {
                'id': 2,
                'period': 'Julho/2025',
                'amount': 'R$ 99,90',
                'status': 'Paga',
                'due_date': '05/07/2025',
                'paid_date': '02/07/2025',
            },
            {
                'id': 3,
                'period': 'Junho/2025',
                'amount': 'R$ 99,90',
                'status': 'Paga',
                'due_date': '05/06/2025',
                'paid_date': '04/06/2025',
            },
        ]
        
        # Mock payment method
        context['payment_method'] = {
            'type': 'Cartão de Crédito',
            'last_digits': '•••• 4242',
            'expiry': '12/2026',
            'name': 'João Silva',
        }
        
        # Available plans for upgrade
        context['available_plans'] = [
            {
                'id': 1,
                'name': 'Básico',
                'price': 'R$ 49,90',
                'messages_quota': 50,
                'sms_quota': 25,
                'whatsapp_quota': 10,
                'is_current': False,
            },
            {
                'id': 2,
                'name': 'Profissional',
                'price': 'R$ 99,90',
                'messages_quota': 100,
                'sms_quota': 50,
                'whatsapp_quota': 20,
                'is_current': True,
            },
            {
                'id': 3,
                'name': 'Empresarial',
                'price': 'R$ 199,90',
                'messages_quota': 250,
                'sms_quota': 125,
                'whatsapp_quota': 50,
                'is_current': False,
            },
        ]
        
        context['title'] = 'Faturamento'
        return context
