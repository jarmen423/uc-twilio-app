"""Database package for UC SMS Health Tracker."""

from database.db_interface import get_database_handler, DatabaseHandler

__all__ = ["get_database_handler", "DatabaseHandler"]
