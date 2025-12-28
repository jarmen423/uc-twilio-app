"""Formatters for symptom report data.

Provides utilities for formatting data into SMS-friendly text.
"""

from datetime import datetime
from typing import List, Tuple


def format_entry_line(date_str: str, urgency: str) -> str:
    """Format a single entry into a compact line.
    
    Args:
        date_str: Date string in YYYY-MM-DD format.
        urgency: Urgency score as string, or empty.
        
    Returns:
        Formatted string like "Mon 12/23: 5/10".
    """
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
        day_name = date.strftime("%a")
        date_short = date.strftime("%m/%d")
        
        if urgency and urgency.strip():
            return f"{day_name} {date_short}: {urgency}/10"
        else:
            return f"{day_name} {date_short}: --"
    except ValueError:
        # If date parsing fails, just use the raw values
        if urgency and urgency.strip():
            return f"{date_str}: {urgency}/10"
        return f"{date_str}: --"


def format_weekly_summary(entries: List[Tuple[str, str, str, str]]) -> str:
    """Format a list of symptom entries into an SMS-friendly summary.
    
    Args:
        entries: List of tuples (date, time, symptom_note, urgency).
        
    Returns:
        Formatted multi-line string suitable for SMS.
    """
    if not entries:
        return "No entries recorded in the last 7 days."
    
    # Group entries by date (take highest urgency if multiple per day)
    daily_urgencies = {}
    for date, time, note, urgency in entries:
        if date not in daily_urgencies:
            daily_urgencies[date] = []
        if urgency and urgency.strip():
            try:
                daily_urgencies[date].append(int(urgency))
            except ValueError:
                pass
    
    # Format each day
    lines = ["Last 7 days:"]
    for date in sorted(daily_urgencies.keys()):
        urgencies = daily_urgencies[date]
        if urgencies:
            # Use max urgency for the day
            max_urgency = max(urgencies)
            lines.append(format_entry_line(date, str(max_urgency)))
        else:
            lines.append(format_entry_line(date, ""))
    
    # Add summary stats
    all_urgencies = []
    for urgencies in daily_urgencies.values():
        all_urgencies.extend(urgencies)
    
    if all_urgencies:
        avg_urgency = sum(all_urgencies) / len(all_urgencies)
        lines.append(f"Avg: {avg_urgency:.1f}/10")
    
    return "\n".join(lines)


def format_detailed_entry(
    date: str,
    time: str,
    symptom_note: str,
    urgency: str
) -> str:
    """Format a single entry with full details.
    
    Args:
        date: Date string.
        time: Time string.
        symptom_note: Full symptom description.
        urgency: Urgency score as string.
        
    Returns:
        Formatted multi-line string.
    """
    urgency_display = f"{urgency}/10" if urgency and urgency.strip() else "N/A"
    return f"[{date} {time}] Urgency: {urgency_display}\n{symptom_note}"
