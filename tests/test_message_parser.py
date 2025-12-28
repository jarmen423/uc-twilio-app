"""Tests for message parser module."""

import pytest
from sms.message_parser import (
    parse_symptom_report,
    detect_command,
    CommandType,
    is_valid_symptom_report,
)


class TestParseSymptomReport:
    """Tests for parse_symptom_report function."""
    
    def test_urgency_with_slash_notation(self):
        """Test extraction of urgency in X/10 format."""
        message, urgency = parse_symptom_report("Had cramps today, urgency 7/10")
        assert urgency == 7
        assert "cramps" in message
    
    def test_urgency_with_colon(self):
        """Test extraction of urgency: X format."""
        message, urgency = parse_symptom_report("Feeling bad. Urgency: 5")
        assert urgency == 5
    
    def test_urgency_out_of_ten(self):
        """Test extraction of 'X out of 10' format."""
        message, urgency = parse_symptom_report("3 out of 10 today, not bad")
        assert urgency == 3
    
    def test_urgency_max_value(self):
        """Test extraction of maximum urgency (10)."""
        message, urgency = parse_symptom_report("Emergency! 10/10 urgency!")
        assert urgency == 10
    
    def test_urgency_min_value(self):
        """Test extraction of minimum urgency (1)."""
        message, urgency = parse_symptom_report("Feeling great, just 1/10")
        assert urgency == 1
    
    def test_standalone_number(self):
        """Test fallback to standalone number detection."""
        message, urgency = parse_symptom_report("Had 2 BMs today, feeling 6")
        # Should pick up 6 as standalone number
        assert urgency in [2, 6]  # Either is valid
    
    def test_no_urgency(self):
        """Test message with no detectable urgency."""
        message, urgency = parse_symptom_report("Feeling okay today")
        assert urgency is None
    
    def test_message_preserved(self):
        """Test that original message is preserved."""
        original = "  Had some issues today, urgency 4/10  "
        message, _ = parse_symptom_report(original)
        assert message == original.strip()
    
    def test_case_insensitive(self):
        """Test case-insensitive urgency detection."""
        message, urgency = parse_symptom_report("URGENCY: 8")
        assert urgency == 8


class TestDetectCommand:
    """Tests for detect_command function."""
    
    def test_link_keyword(self):
        """Test detection of 'link' keyword."""
        assert detect_command("Send me the link") == CommandType.GET_LINK
    
    def test_sheet_keyword(self):
        """Test detection of 'sheet' keyword."""
        assert detect_command("Where's my sheet?") == CommandType.GET_LINK
    
    def test_spreadsheet_keyword(self):
        """Test detection of 'spreadsheet' keyword."""
        assert detect_command("Spreadsheet please") == CommandType.GET_LINK
    
    def test_summary_keyword(self):
        """Test detection of 'summary' keyword."""
        assert detect_command("Give me a summary") == CommandType.GET_SUMMARY
    
    def test_last_week_keyword(self):
        """Test detection of 'last week' keyword."""
        assert detect_command("How was last week?") == CommandType.GET_SUMMARY
    
    def test_report_keyword(self):
        """Test detection of 'report' keyword."""
        assert detect_command("Report") == CommandType.GET_SUMMARY
    
    def test_data_entry_default(self):
        """Test that normal messages are classified as data entry."""
        assert detect_command("Had 3 BMs, urgency 5/10") == CommandType.DATA_ENTRY
    
    def test_case_insensitive(self):
        """Test case-insensitive keyword detection."""
        assert detect_command("LINK") == CommandType.GET_LINK
        assert detect_command("SUMMARY") == CommandType.GET_SUMMARY


class TestIsValidSymptomReport:
    """Tests for is_valid_symptom_report function."""
    
    def test_valid_report(self):
        """Test that valid symptom reports pass."""
        assert is_valid_symptom_report("Had cramps today, 5/10") is True
    
    def test_empty_message(self):
        """Test that empty messages fail."""
        assert is_valid_symptom_report("") is False
        assert is_valid_symptom_report("   ") is False
    
    def test_too_short(self):
        """Test that very short messages fail."""
        assert is_valid_symptom_report("a") is False
    
    def test_command_not_symptom(self):
        """Test that commands are not classified as symptoms."""
        assert is_valid_symptom_report("link") is False
        assert is_valid_symptom_report("summary") is False
