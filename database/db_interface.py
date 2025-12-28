"""Unified database interface for symptom data persistence.

Factory pattern to provide the appropriate handler based on configuration.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Protocol, Tuple, Union

from config import get_config
from database.sheets_handler import GoogleSheetsHandler
from database.sqlite_handler import SQLiteHandler

logger = logging.getLogger(__name__)


class DatabaseHandler(Protocol):
    """Protocol defining the database handler interface.
    
    All database handlers must implement these methods.
    """
    
    def append_log(
        self,
        timestamp: datetime,
        raw_message: str,
        urgency: Optional[int] = None
    ) -> bool:
        """Append a new symptom log entry."""
        ...
    
    def get_entries_since(self, days: int = 7) -> List[Tuple[str, str, str, str]]:
        """Get symptom entries from the last N days."""
        ...
    
    def get_sheet_url(self) -> str:
        """Get the data location URL or path."""
        ...


# Singleton handler instance
_handler: Optional[Union[GoogleSheetsHandler, SQLiteHandler]] = None


def get_database_handler() -> Union[GoogleSheetsHandler, SQLiteHandler]:
    """Get the configured database handler.
    
    Uses Google Sheets if configured, falls back to SQLite otherwise.
    
    Returns:
        The appropriate database handler instance.
    """
    global _handler
    
    if _handler is not None:
        return _handler
    
    config = get_config()
    
    if config.google_sheets.is_configured:
        logger.info("Using Google Sheets for data persistence")
        _handler = GoogleSheetsHandler(
            credentials=config.google_sheets.credentials,
            sheet_url=config.google_sheets.sheet_url,
        )
    else:
        logger.info("Google Sheets not configured, using SQLite fallback")
        _handler = SQLiteHandler()
    
    return _handler


def reset_handler() -> None:
    """Reset the singleton handler (useful for testing)."""
    global _handler
    _handler = None
