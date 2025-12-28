"""SQLite handler for symptom data persistence.

Fallback database when Google Sheets is not configured.
"""

import logging
import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

# Default database file location
DEFAULT_DB_PATH = Path(__file__).parent.parent / "symptoms.db"


class SQLiteHandler:
    """Handler for SQLite data persistence.
    
    Attributes:
        db_path: Path to the SQLite database file.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize the SQLite handler.
        
        Args:
            db_path: Path to database file. Uses default if not specified.
        """
        self.db_path = db_path or str(DEFAULT_DB_PATH)
        self._initialized = False
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection, initializing schema if needed.
        
        Returns:
            SQLite connection object.
        """
        conn = sqlite3.connect(self.db_path)
        
        if not self._initialized:
            self._initialize_schema(conn)
            self._initialized = True
        
        return conn
    
    def _initialize_schema(self, conn: sqlite3.Connection) -> None:
        """Create the symptoms table if it doesn't exist.
        
        Args:
            conn: Active database connection.
        """
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS symptoms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                symptom_note TEXT NOT NULL,
                urgency INTEGER
            )
        """)
        conn.commit()
        logger.info(f"Initialized SQLite database at {self.db_path}")
    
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
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO symptoms (date, time, symptom_note, urgency)
                VALUES (?, ?, ?, ?)
                """,
                (
                    timestamp.strftime("%Y-%m-%d"),
                    timestamp.strftime("%H:%M:%S"),
                    raw_message,
                    urgency,
                )
            )
            conn.commit()
            conn.close()
            logger.info(f"Appended symptom log to SQLite: {raw_message[:50]}...")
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
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cutoff = datetime.now() - timedelta(days=days)
            cutoff_str = cutoff.strftime("%Y-%m-%d")
            
            cursor.execute(
                """
                SELECT date, time, symptom_note, 
                       COALESCE(CAST(urgency AS TEXT), '') as urgency
                FROM symptoms
                WHERE date >= ?
                ORDER BY date ASC, time ASC
                """,
                (cutoff_str,)
            )
            
            entries = cursor.fetchall()
            conn.close()
            return entries
        except Exception as e:
            logger.error(f"Failed to get entries: {e}")
            return []
    
    def get_sheet_url(self) -> str:
        """Get the database location (for consistency with Sheets handler).
        
        Returns:
            The database file path.
        """
        return f"SQLite database: {self.db_path}"
