"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern to find employee IDs: E followed by digits (like E012, e012)
EMPLOYEE_ID_PATTERN = re.compile(r'\bE\d+\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all employee IDs in the message text
    found_ids = EMPLOYEE_ID_PATTERN.findall(text)
    
    # Check each found ID against the asker's ID (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            # Found an ID that isn't the asker's own
            return {
                "title": "Access restricted",
                "reason": "You can only view your own expense claims."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
