"""Configuration module for UC SMS Health Tracker.

Loads and validates environment variables with sensible defaults.
Uses python-dotenv to load from .env file.
"""

import json
import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class ConfigurationError(Exception):
    """Raised when required configuration is missing or invalid."""
    pass


@dataclass
class TwilioConfig:
    """Twilio API configuration."""
    account_sid: str
    auth_token: str
    sender_phone: str
    target_phone: str


@dataclass
class GoogleSheetsConfig:
    """Google Sheets configuration."""
    credentials: Optional[dict]
    sheet_url: Optional[str]
    
    @property
    def is_configured(self) -> bool:
        """Check if Google Sheets is properly configured."""
        return self.credentials is not None and self.sheet_url is not None


@dataclass
class SchedulerConfig:
    """Scheduler configuration."""
    prompt_hour: int
    prompt_minute: int
    timezone: str


@dataclass
class FlaskConfig:
    """Flask application configuration."""
    secret_key: str
    debug: bool
    port: int


@dataclass
class Config:
    """Main configuration container."""
    twilio: TwilioConfig
    google_sheets: GoogleSheetsConfig
    scheduler: SchedulerConfig
    flask: FlaskConfig


def _get_required_env(key: str) -> str:
    """Get a required environment variable.
    
    Args:
        key: The environment variable name.
        
    Returns:
        The environment variable value.
        
    Raises:
        ConfigurationError: If the variable is not set.
    """
    value = os.getenv(key)
    if not value:
        raise ConfigurationError(
            f"Required environment variable '{key}' is not set. "
            f"Please check your .env file."
        )
    return value


def _get_optional_env(key: str, default: str = "") -> str:
    """Get an optional environment variable with a default.
    
    Args:
        key: The environment variable name.
        default: Default value if not set.
        
    Returns:
        The environment variable value or default.
    """
    return os.getenv(key, default)


def _parse_google_credentials(creds_str: str) -> Optional[dict]:
    """Parse Google credentials from JSON string.
    
    Args:
        creds_str: JSON string of service account credentials.
        
    Returns:
        Parsed credentials dict or None if invalid/empty.
    """
    if not creds_str:
        return None
    try:
        return json.loads(creds_str)
    except json.JSONDecodeError:
        return None


def load_config() -> Config:
    """Load and validate all configuration.
    
    Returns:
        Complete Config object with all settings.
        
    Raises:
        ConfigurationError: If required configuration is missing.
    """
    # Parse Google credentials
    google_creds_str = _get_optional_env("GOOGLE_CREDENTIALS")
    google_creds = _parse_google_credentials(google_creds_str)
    google_sheet_url = _get_optional_env("GOOGLE_SHEET_URL") or None
    
    return Config(
        twilio=TwilioConfig(
            account_sid=_get_required_env("TWILIO_ACCOUNT_SID"),
            auth_token=_get_required_env("TWILIO_AUTH_TOKEN"),
            sender_phone=_get_required_env("SENDER_PHONE"),
            target_phone=_get_required_env("TARGET_PHONE"),
        ),
        google_sheets=GoogleSheetsConfig(
            credentials=google_creds,
            sheet_url=google_sheet_url,
        ),
        scheduler=SchedulerConfig(
            prompt_hour=int(_get_optional_env("DAILY_PROMPT_HOUR", "19")),
            prompt_minute=int(_get_optional_env("DAILY_PROMPT_MINUTE", "0")),
            timezone=_get_optional_env("SCHEDULER_TIMEZONE", "America/New_York"),
        ),
        flask=FlaskConfig(
            secret_key=_get_optional_env("FLASK_SECRET_KEY", "dev-secret-key"),
            debug=_get_optional_env("FLASK_DEBUG", "False").lower() == "true",
            port=int(_get_optional_env("PORT", "5000")),
        ),
    )


# Singleton config instance - lazily loaded
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the singleton configuration instance.
    
    Returns:
        The loaded Config object.
        
    Raises:
        ConfigurationError: If required configuration is missing.
    """
    global _config
    if _config is None:
        _config = load_config()
    return _config
