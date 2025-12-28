"""Message parser for symptom reports and command detection.

Extracts urgency scores and detects special keywords from incoming messages.
"""

import re
from enum import Enum, auto
from typing import Optional, Tuple


class CommandType(Enum):
    """Types of commands that can be detected in messages."""
    DATA_ENTRY = auto()     # Normal symptom report
    GET_LINK = auto()       # Request for sheet/database link
    GET_SUMMARY = auto()    # Request for weekly summary


# Regex pattern to find urgency scores (1-10)
# Matches standalone numbers 1-10, or patterns like "urgency: 5", "5/10"
URGENCY_PATTERNS = [
    r"\b(?:urgency[:\s]*)?(\d|10)\s*/\s*10\b",  # "5/10" or "urgency: 5/10"
    r"\burgency[:\s]*(\d|10)\b",                 # "urgency: 5" or "urgency 5"
    r"\b(\d|10)\s*(?:out of|of)\s*10\b",         # "5 out of 10"
]

# Compile all patterns
URGENCY_REGEX = re.compile(
    "|".join(URGENCY_PATTERNS),
    re.IGNORECASE
)

# Keywords for command detection
LINK_KEYWORDS = {"link", "sheet", "spreadsheet", "url", "database"}
SUMMARY_KEYWORDS = {"summary", "report", "last week", "lastweek", "weekly", "history"}


def parse_symptom_report(message: str) -> Tuple[str, Optional[int]]:
    """Parse a symptom report message to extract urgency score.
    
    Args:
        message: The raw message text.
        
    Returns:
        Tuple of (cleaned_message, urgency_score).
        urgency_score is None if no valid score was detected.
    """
    urgency = None
    
    # Try to find urgency score
    match = URGENCY_REGEX.search(message)
    if match:
        # Get the first non-None group (different patterns have different groups)
        for group in match.groups():
            if group is not None:
                try:
                    score = int(group)
                    if 1 <= score <= 10:
                        urgency = score
                        break
                except ValueError:
                    continue
    
    # If no pattern matched, try to find any standalone number 1-10
    if urgency is None:
        standalone_match = re.search(r"\b([1-9]|10)\b", message)
        if standalone_match:
            try:
                urgency = int(standalone_match.group(1))
            except ValueError:
                pass
    
    return message.strip(), urgency


def detect_command(message: str) -> CommandType:
    """Detect the type of command in a message.
    
    Args:
        message: The raw message text.
        
    Returns:
        The detected CommandType.
    """
    message_lower = message.lower()
    
    # Check for link keywords
    for keyword in LINK_KEYWORDS:
        if keyword in message_lower:
            return CommandType.GET_LINK
    
    # Check for summary keywords
    for keyword in SUMMARY_KEYWORDS:
        if keyword in message_lower:
            return CommandType.GET_SUMMARY
    
    # Default to data entry
    return CommandType.DATA_ENTRY


def is_valid_symptom_report(message: str) -> bool:
    """Check if a message appears to be a valid symptom report.
    
    Args:
        message: The raw message text.
        
    Returns:
        True if the message has enough content to be a symptom report.
    """
    # Must have at least some content
    if len(message.strip()) < 2:
        return False
    
    # If it's a command, it's not a symptom report
    command = detect_command(message)
    if command != CommandType.DATA_ENTRY:
        return False
    
    return True
