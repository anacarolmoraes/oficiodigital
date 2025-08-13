from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.utils import timezone
from datetime import timedelta
import random


class ReportsDashboardView(LoginRequiredMixin, TemplateView):
    """
    View to display a dashboard with message and usage statistics.
    
    Shows charts and metrics about message delivery, channel usage,
    and trends over time. For MVP, this shows placeholder data.
    """
    template_name = 'reports/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get the current date for reference
        today = timezone.now().date()
        
        # Mock message counts by status
        context['message_status_counts'] = {
            'total': 157,
            'sent': 157,
            'delivered': 142,
            'read': 98,
            'failed': 15,
        }
        
        # Mock message counts by channel
        context['channel_distribution'] = {
            'email': 94,
            'sms': 43,
            'whatsapp': 20,
        }
        
        # Mock message counts by day (last 7 days)
        daily_data = []
        for i in range(6, -1, -1):
            date = today - timedelta(days=i)
            daily_data.append({
                'date': date.strftime('%d/%m'),
                'count': random.randint(5, 25),
            })
        context['daily_messages'] = daily_data
        
        # Mock message counts by hour (for today)
        hourly_data = []
        for i in range(24):
            hour = f"{i:02d}:00"
            if i <= timezone.now().hour:
                hourly_data.append({
                    'hour': hour,
                    'count': random.randint(0, 8),
                })
            else:
                hourly_data.append({
                    'hour': hour,
                    'count': 0,
                })
        context['hourly_messages'] = hourly_data
        
        # Mock delivery performance
        context['delivery_performance'] = {
            'avg_delivery_time': '1.8 segundos',
            'delivery_success_rate': '90.4%',
            'read_rate': '62.4%',
            'failure_rate': '9.6%',
        }
        
        # Mock top contacts
        context['top_contacts'] = [
            {'name': 'João Silva', 'email': 'joao.silva@example.com', 'count': 12},
            {'name': 'Maria Oliveira', 'email': 'maria@empresa.com.br', 'count': 9},
            {'name': 'Carlos Pereira', 'email': 'carlos.pereira@org.com.br', 'count': 7},
            {'name': 'Ana Santos', 'email': 'ana.santos@email.com', 'count': 5},
            {'name': 'Roberto Almeida', 'email': 'roberto@contato.com', 'count': 4},
        ]
        
        # Mock top templates
        context['top_templates'] = [
            {'name': 'Notificação Judicial', 'count': 18},
            {'name': 'Cobrança de Débito', 'count': 15},
            {'name': 'Confirmação de Reunião', 'count': 11},
            {'name': 'Aviso de Vencimento', 'count': 8},
            {'name': 'Resposta Padrão', 'count': 6},
        ]
        
        # Mock monthly trends (last 6 months)
        monthly_data = []
        for i in range(5, -1, -1):
            month_date = today.replace(day=1) - timedelta(days=i*30)
            monthly_data.append({
                'month': month_date.strftime('%b/%y'),
                'email': random.randint(30, 100),
                'sms': random.randint(10, 50),
                'whatsapp': random.randint(5, 25),
            })
        context['monthly_trends'] = monthly_data
        
        context['title'] = 'Dashboard'
        return context
