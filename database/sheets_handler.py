"""Google Sheets handler for symptom data persistence.

Uses gspread library with service account authentication.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

import gspread
from google.oauth2.service_account import Credentials

logger = logging.getLogger(__name__)

# Google Sheets API scopes required for read/write access
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# Expected column headers
HEADERS = ["Date", "Time", "Symptom Note", "Urgency"]


class GoogleSheetsHandler:
    """Handler for Google Sheets data persistence.
    
    Attributes:
        credentials: Service account credentials dict.
        sheet_url: URL of the Google Sheet.
    """
    
    def __init__(self, credentials: dict, sheet_url: str):
        """Initialize the Google Sheets handler.
        
        Args:
            credentials: Service account credentials as a dict.
            sheet_url: URL of the Google Sheet to use.
        """
        self.credentials = credentials
        self.sheet_url = sheet_url
        self._client: Optional[gspread.Client] = None
        self._sheet: Optional[gspread.Worksheet] = None
    
    def _authenticate(self) -> gspread.Client:
        """Authenticate with Google Sheets API.
        
        Returns:
            Authenticated gspread client.
            
        Raises:
            Exception: If authentication fails.
        """
        if self._client is None:
            creds = Credentials.from_service_account_info(
                self.credentials,
                scopes=SCOPES
            )
            self._client = gspread.authorize(creds)
            logger.info("Successfully authenticated with Google Sheets API")
        return self._client
    
    def _get_sheet(self) -> gspread.Worksheet:
        """Get the worksheet, initializing headers if needed.
        
        Returns:
            The gspread Worksheet object.
        """
        if self._sheet is None:
            client = self._authenticate()
            spreadsheet = client.open_by_url(self.sheet_url)
            self._sheet = spreadsheet.sheet1
            
            # Initialize headers if sheet is empty
            if not self._sheet.row_values(1):
                self._sheet.update("A1:D1", [HEADERS])
                logger.info("Initialized sheet headers")
        
        return self._sheet
    
    def append_log(
        self,
        timestamp: datetime,
        raw_message: str,
        urgency: Optional[int] = None
    ) -> bool:
        """Append a new symptom log entry.
        
        Args:
            timestamp: When the symptom was reported.
            raw_message: The full message content.
            urgency: Urgency rating 1-10, or None if not detected.
            
        Returns:
            True if successfully appended, False otherwise.
        """
        try:
            sheet = self._get_sheet()
            row = [
                timestamp.strftime("%Y-%m-%d"),
                timestamp.strftime("%H:%M:%S"),
                raw_message,
                str(urgency) if urgency is not None else "",
            ]
            sheet.append_row(row, value_input_option="USER_ENTERED")
            logger.info(f"Appended symptom log: {row}")
            return True
        except Exception as e:
            logger.error(f"Failed to append log: {e}")
            return False
    
    def get_entries_since(self, days: int = 7) -> List[Tuple[str, str, str, str]]:
        """Get symptom entries from the last N days.
        
        Args:
            days: Number of days to look back (default 7).
            
        Returns:
            List of tuples: (date, time, symptom_note, urgency).
        """
        try:
            sheet = self._get_sheet()
            all_rows = sheet.get_all_values()
            
            if len(all_rows) <= 1:  # Only headers or empty
                return []
            
            # Calculate cutoff date
            cutoff = datetime.now() - timedelta(days=days)
            cutoff_str = cutoff.strftime("%Y-%m-%d")
            
            # Filter rows by date (skip header row)
            entries = []
            for row in all_rows[1:]:
                if len(row) >= 4 and row[0] >= cutoff_str:
                    entries.append((row[0], row[1], row[2], row[3]))
            
            return entries
        except Exception as e:
            logger.error(f"Failed to get entries: {e}")
            return []
    
    def get_sheet_url(self) -> str:
        """Get the shareable sheet URL.
        
        Returns:
            The Google Sheet URL.
        """
        return self.sheet_url
