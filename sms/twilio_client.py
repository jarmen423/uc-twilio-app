"""Twilio SMS client wrapper.

Handles sending and receiving SMS messages via Twilio API.
"""

import logging
from typing import Optional

from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse

from config import get_config

logger = logging.getLogger(__name__)

# Daily prompt message
DAILY_PROMPT_MESSAGE = (
    "How were your symptoms today? "
    "Rate urgency (1-10) and describe any symptoms."
)


class TwilioClient:
    """Wrapper for Twilio SMS operations.
    
    Attributes:
        account_sid: Twilio account SID.
        auth_token: Twilio auth token.
        sender_phone: The Twilio phone number to send from.
        target_phone: Default recipient phone number.
    """
    
    def __init__(
        self,
        account_sid: Optional[str] = None,
        auth_token: Optional[str] = None,
        sender_phone: Optional[str] = None,
        target_phone: Optional[str] = None,
    ):
        """Initialize the Twilio client.
        
        Args:
            account_sid: Twilio account SID. Uses config if not provided.
            auth_token: Twilio auth token. Uses config if not provided.
            sender_phone: Sender phone number. Uses config if not provided.
            target_phone: Target phone number. Uses config if not provided.
        """
        config = get_config()
        
        self.account_sid = account_sid or config.twilio.account_sid
        self.auth_token = auth_token or config.twilio.auth_token
        self.sender_phone = sender_phone or config.twilio.sender_phone
        self.target_phone = target_phone or config.twilio.target_phone
        
        self._client: Optional[Client] = None
    
    def _get_client(self) -> Client:
        """Get the Twilio client, initializing if needed.
        
        Returns:
            Twilio Client instance.
        """
        if self._client is None:
            self._client = Client(self.account_sid, self.auth_token)
            logger.info("Initialized Twilio client")
        return self._client
    
    def send_sms(self, to: str, body: str) -> bool:
        """Send an SMS message.
        
        Args:
            to: Recipient phone number (E.164 format).
            body: Message content.
            
        Returns:
            True if message was sent successfully, False otherwise.
        """
        try:
            client = self._get_client()
            message = client.messages.create(
                body=body,
                from_=self.sender_phone,
                to=to,
            )
            logger.info(f"Sent SMS to {to}: SID={message.sid}")
            return True
        except Exception as e:
            logger.error(f"Failed to send SMS to {to}: {e}")
            return False
    
    def send_daily_prompt(self) -> bool:
        """Send the daily symptom check prompt to the target phone.
        
        Returns:
            True if message was sent successfully, False otherwise.
        """
        logger.info(f"Sending daily prompt to {self.target_phone}")
        return self.send_sms(self.target_phone, DAILY_PROMPT_MESSAGE)
    
    @staticmethod
    def create_twiml_response(message: str) -> str:
        """Create a TwiML response for webhook replies.
        
        Args:
            message: The message to send in response.
            
        Returns:
            TwiML XML string.
        """
        response = MessagingResponse()
        response.message(message)
        return str(response)


# Singleton client instance
_client: Optional[TwilioClient] = None


def get_twilio_client() -> TwilioClient:
    """Get the singleton Twilio client instance.
    
    Returns:
        TwilioClient instance.
    """
    global _client
    if _client is None:
        _client = TwilioClient()
    return _client
