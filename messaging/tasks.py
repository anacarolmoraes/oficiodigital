"""
Celery tasks for the messaging app.

This module contains asynchronous tasks for sending messages via different channels
(email, SMS, WhatsApp) and handling message status updates.
"""

import logging
import os
import time
from datetime import datetime

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from messaging.models import Message, MessageStatusEvent

logger = logging.getLogger(__name__)


class EmailSender:
    """
    Placeholder class for sending emails via AWS SES.
    
    In the MVP, this just simulates sending and logs the action.
    In production, this would integrate with AWS SES.
    """
    
    def send(self, message):
        """
        Simulate sending an email.
        
        Args:
            message (Message): The message to send
            
        Returns:
            dict: Response data with message ID and status
        """
        logger.info(f"Simulating email send to {message.to_email}: {message.subject}")
        
        # Simulate network delay
        time.sleep(0.5)
        
        # Return simulated response
        return {
            'message_id': f"simulated-email-{message.id}",
            'status': 'sent',
            'timestamp': datetime.now().isoformat()
        }


class SMSSender:
    """
    Placeholder class for sending SMS via Zenvia.
    
    In the MVP, this just simulates sending and logs the action.
    In production, this would integrate with Zenvia's API.
    """
    
    def __init__(self, api_token=None):
        """
        Initialize the SMS sender with optional API token.
        
        Args:
            api_token (str, optional): Zenvia API token
        """
        self.api_token = api_token or os.environ.get('ZENVIA_API_TOKEN')
        self.has_credentials = bool(self.api_token)
    
    def send(self, message):
        """
        Simulate sending an SMS.
        
        Args:
            message (Message): The message to send
            
        Returns:
            dict: Response data with message ID and status
        """
        if self.has_credentials:
            logger.info(f"Would call Zenvia API to send SMS to {message.to_phone}")
        else:
            logger.info(f"Simulating SMS send to {message.to_phone}")
        
        # Simulate network delay
        time.sleep(0.5)
        
        # Return simulated response
        return {
            'message_id': f"simulated-sms-{message.id}",
            'status': 'sent',
            'timestamp': datetime.now().isoformat()
        }


class WhatsAppSender:
    """
    Placeholder class for sending WhatsApp messages via Zenvia.
    
    In the MVP, this just simulates sending and logs the action.
    In production, this would integrate with Zenvia's API.
    """
    
    def __init__(self, api_token=None):
        """
        Initialize the WhatsApp sender with optional API token.
        
        Args:
            api_token (str, optional): Zenvia API token
        """
        self.api_token = api_token or os.environ.get('ZENVIA_API_TOKEN')
        self.has_credentials = bool(self.api_token)
        self.whatsapp_enabled = os.environ.get('ZENVIA_WHATSAPP_ENABLED', 'false').lower() == 'true'
    
    def send(self, message):
        """
        Simulate sending a WhatsApp message.
        
        Args:
            message (Message): The message to send
            
        Returns:
            dict: Response data with message ID and status
        """
        if not self.whatsapp_enabled:
            logger.warning("WhatsApp sending is disabled. Enable with ZENVIA_WHATSAPP_ENABLED=true")
            return {
                'message_id': None,
                'status': 'failed',
                'error': 'WhatsApp sending is disabled',
                'timestamp': datetime.now().isoformat()
            }
        
        if self.has_credentials:
            logger.info(f"Would call Zenvia API to send WhatsApp to {message.to_phone}")
        else:
            logger.info(f"Simulating WhatsApp send to {message.to_phone}")
        
        # Simulate network delay
        time.sleep(0.5)
        
        # Return simulated response
        return {
            'message_id': f"simulated-whatsapp-{message.id}",
            'status': 'sent',
            'timestamp': datetime.now().isoformat()
        }


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_message_task(self, message_id):
    """
    Task to send a message via the appropriate channel.
    
    Args:
        message_id (str): The ID of the message to send
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Get the message
        try:
            message = Message.objects.get(id=message_id)
        except Message.DoesNotExist:
            logger.error(f"Message with ID {message_id} not found")
            return False
        
        # Check if message is already sent or failed
        if message.status in [Message.STATUS_SENT, Message.STATUS_DELIVERED, Message.STATUS_READ, Message.STATUS_FAILED]:
            logger.warning(f"Message {message_id} already has status {message.status}, not sending again")
            return False
        
        # Update message status to indicate we're processing it
        message.status = Message.STATUS_QUEUED
        message.save(update_fields=['status'])
        
        # Send based on channel
        response = None
        if message.channel == Message.CHANNEL_EMAIL:
            # Send via email
            sender = EmailSender()
            response = sender.send(message)
            
        elif message.channel == Message.CHANNEL_SMS:
            # Send via SMS
            sender = SMSSender()
            response = sender.send(message)
            
        elif message.channel == Message.CHANNEL_WHATSAPP:
            # Send via WhatsApp
            sender = WhatsAppSender()
            response = sender.send(message)
            
        else:
            # Unknown channel
            logger.error(f"Unknown channel {message.channel} for message {message_id}")
            message.add_status_event(
                MessageStatusEvent.EVENT_FAILED,
                payload={'error': f"Unknown channel: {message.channel}"}
            )
            return False
        
        # Process response
        if response and response.get('status') == 'sent':
            # Mark as sent
            message.status = Message.STATUS_SENT
            message.sent_at = timezone.now()
            message.save(update_fields=['status', 'sent_at'])
            
            # Add status event
            message.add_status_event(
                MessageStatusEvent.EVENT_SENT,
                payload=response
            )
            
            logger.info(f"Message {message_id} sent successfully via {message.channel}")
            return True
        else:
            # Handle failure
            error_message = response.get('error', 'Unknown error') if response else 'No response'
            logger.error(f"Failed to send message {message_id}: {error_message}")
            
            # Mark as failed
            message.status = Message.STATUS_FAILED
            message.save(update_fields=['status'])
            
            # Add status event
            message.add_status_event(
                MessageStatusEvent.EVENT_FAILED,
                payload={'error': error_message}
            )
            
            return False
    
    except Exception as e:
        logger.exception(f"Error sending message {message_id}: {str(e)}")
        
        # Try to update message status if possible
        try:
            message = Message.objects.get(id=message_id)
            message.status = Message.STATUS_FAILED
            message.save(update_fields=['status'])
            
            message.add_status_event(
                MessageStatusEvent.EVENT_FAILED,
                payload={'error': str(e)}
            )
        except Exception:
            pass
        
        # Retry the task if we haven't exceeded max retries
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying message {message_id} (attempt {self.request.retries + 1})")
            raise self.retry(exc=e)
        
        return False


@shared_task
def simulate_message_delivery(message_id, delay_seconds=10):
    """
    Task to simulate message delivery after a delay.
    
    This task is useful for testing and demonstrations. It simulates
    a message being delivered after a specified delay.
    
    Args:
        message_id (str): The ID of the message to mark as delivered
        delay_seconds (int): Delay in seconds before marking as delivered
        
    Returns:
        bool: True if successful, False otherwise
    """
    # Simulate network delay
    time.sleep(delay_seconds)
    
    try:
        # Get the message
        try:
            message = Message.objects.get(id=message_id)
        except Message.DoesNotExist:
            logger.error(f"Message with ID {message_id} not found")
            return False
        
        # Only update if message is in sent status
        if message.status != Message.STATUS_SENT:
            logger.warning(f"Message {message_id} has status {message.status}, not marking as delivered")
            return False
        
        # Mark as delivered
        message.status = Message.STATUS_DELIVERED
        message.delivered_at = timezone.now()
        message.save(update_fields=['status', 'delivered_at'])
        
        # Add status event
        message.add_status_event(
            MessageStatusEvent.EVENT_DELIVERED,
            payload={
                'simulated': True,
                'timestamp': datetime.now().isoformat()
            }
        )
        
        logger.info(f"Message {message_id} marked as delivered (simulated)")
        return True
        
    except Exception as e:
        logger.exception(f"Error simulating delivery for message {message_id}: {str(e)}")
        return False
