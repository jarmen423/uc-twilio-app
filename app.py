"""Flask application for UC SMS Health Tracker.

Main entry point with Twilio webhook routes.
"""

import atexit
import logging
from datetime import datetime

from flask import Flask, request, Response

from config import get_config, ConfigurationError
from database import get_database_handler
from scheduler import init_scheduler, shutdown_scheduler
from sms import TwilioClient, parse_symptom_report, detect_command, CommandType
from utils import format_weekly_summary

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Flask application
app = Flask(__name__)


# Response messages
RESPONSE_LOGGED = "Logged. Hope you feel better. 💙"
RESPONSE_NO_DATA = "No symptom data recorded yet."
RESPONSE_ERROR = "Sorry, something went wrong. Please try again."


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint.
    
    Returns:
        JSON response with status.
    """
    return {"status": "healthy", "service": "uc-sms-tracker"}


@app.route("/sms", methods=["POST"])
def handle_sms():
    """Handle incoming SMS messages from Twilio webhook.
    
    Processes the message and returns appropriate TwiML response.
    
    Returns:
        TwiML response for Twilio.
    """
    # Extract message details from Twilio POST data
    incoming_message = request.form.get("Body", "").strip()
    from_number = request.form.get("From", "")
    
    logger.info(f"Received SMS from {from_number}: {incoming_message[:50]}...")
    
    # Detect command type
    command = detect_command(incoming_message)
    
    try:
        if command == CommandType.GET_LINK:
            response_text = handle_link_request()
        elif command == CommandType.GET_SUMMARY:
            response_text = handle_summary_request()
        else:
            response_text = handle_symptom_entry(incoming_message)
    except Exception as e:
        logger.error(f"Error handling SMS: {e}")
        response_text = RESPONSE_ERROR
    
    # Create TwiML response
    twiml = TwilioClient.create_twiml_response(response_text)
    return Response(twiml, mimetype="application/xml")


def handle_symptom_entry(message: str) -> str:
    """Handle a symptom entry message.
    
    Args:
        message: The raw symptom report message.
        
    Returns:
        Response message to send back.
    """
    # Parse the message
    cleaned_message, urgency = parse_symptom_report(message)
    
    # Log to database
    db = get_database_handler()
    timestamp = datetime.now()
    
    success = db.append_log(timestamp, cleaned_message, urgency)
    
    if success:
        if urgency:
            return f"{RESPONSE_LOGGED} (Urgency: {urgency}/10)"
        return RESPONSE_LOGGED
    else:
        return RESPONSE_ERROR


def handle_link_request() -> str:
    """Handle a request for the data link.
    
    Returns:
        The database/sheet URL or location.
    """
    db = get_database_handler()
    url = db.get_sheet_url()
    return f"Your symptom log: {url}"


def handle_summary_request() -> str:
    """Handle a request for a weekly summary.
    
    Returns:
        Formatted summary of last 7 days.
    """
    db = get_database_handler()
    entries = db.get_entries_since(days=7)
    
    if not entries:
        return RESPONSE_NO_DATA
    
    return format_weekly_summary(entries)


def create_app() -> Flask:
    """Application factory for creating the Flask app.
    
    Returns:
        Configured Flask application.
    """
    try:
        config = get_config()
        app.secret_key = config.flask.secret_key
        
        # Initialize scheduler
        init_scheduler(app)
        
        # Register shutdown handler
        atexit.register(shutdown_scheduler)
        
        logger.info("Application initialized successfully")
        return app
        
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        raise


# For running directly with `python app.py`
if __name__ == "__main__":
    try:
        config = get_config()
        create_app()
        
        logger.info(f"Starting Flask server on port {config.flask.port}")
        app.run(
            host="0.0.0.0",
            port=config.flask.port,
            debug=config.flask.debug,
            use_reloader=False,  # Disable reloader to prevent duplicate scheduler
        )
    except ConfigurationError as e:
        logger.error(f"Failed to start: {e}")
        exit(1)
