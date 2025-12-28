"""Tests for formatters module."""

import pytest
from utils.formatters import format_entry_line, format_weekly_summary


class TestFormatEntryLine:
    """Tests for format_entry_line function."""
    
    def test_with_urgency(self):
        """Test formatting with urgency score."""
        result = format_entry_line("2024-12-23", "5")
        assert "Mon" in result
        assert "12/23" in result
        assert "5/10" in result
    
    def test_without_urgency(self):
        """Test formatting without urgency score."""
        result = format_entry_line("2024-12-23", "")
        assert "--" in result
    
    def test_none_urgency(self):
        """Test formatting with None-like urgency."""
        result = format_entry_line("2024-12-23", "   ")
        assert "--" in result
    
    def test_invalid_date(self):
        """Test handling of invalid date format."""
        result = format_entry_line("invalid-date", "5")
        assert "5/10" in result


class TestFormatWeeklySummary:
    """Tests for format_weekly_summary function."""
    
    def test_empty_entries(self):
        """Test with no entries."""
        result = format_weekly_summary([])
        assert "No entries" in result
    
    def test_single_entry(self):
        """Test with a single entry."""
        entries = [("2024-12-23", "10:00:00", "Felt okay", "5")]
        result = format_weekly_summary(entries)
        assert "Last 7 days" in result
        assert "5/10" in result
    
    def test_multiple_entries_same_day(self):
        """Test that max urgency is used for same day."""
        entries = [
            ("2024-12-23", "08:00:00", "Morning", "3"),
            ("2024-12-23", "12:00:00", "Noon", "7"),
            ("2024-12-23", "18:00:00", "Evening", "5"),
        ]
        result = format_weekly_summary(entries)
        # Should show max (7) for that day
        assert "7/10" in result
    
    def test_multiple_days(self):
        """Test with multiple days of entries."""
        entries = [
            ("2024-12-23", "10:00:00", "Day 1", "5"),
            ("2024-12-24", "10:00:00", "Day 2", "3"),
            ("2024-12-25", "10:00:00", "Day 3", "7"),
        ]
        result = format_weekly_summary(entries)
        assert "5/10" in result
        assert "3/10" in result
        assert "7/10" in result
        assert "Avg:" in result
    
    def test_average_calculation(self):
        """Test that average is calculated correctly."""
        entries = [
            ("2024-12-23", "10:00:00", "Day 1", "4"),
            ("2024-12-24", "10:00:00", "Day 2", "6"),
        ]
        result = format_weekly_summary(entries)
        assert "5.0/10" in result  # (4+6)/2 = 5.0
    
    def test_entries_without_urgency(self):
        """Test entries that have no urgency."""
        entries = [
            ("2024-12-23", "10:00:00", "Didn't record urgency", ""),
        ]
        result = format_weekly_summary(entries)
        assert "Last 7 days" in result
        # Should show -- for missing urgency
        assert "--" in result
