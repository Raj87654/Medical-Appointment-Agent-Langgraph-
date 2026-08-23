"""
mock_data.py — In-Memory Mock Data
====================================

This file contains ALL the data for the application.
No database, no SQL, no files — just Python data structures.

This data exists to demonstrate LangGraph tool calling.
The tools in tools.py will read from and write to these structures.
"""

# ── Doctors ────────────────────────────────────────────────────────────
# A simple list of doctor dictionaries.
# In a real system, this would be a database table.
DOCTORS = [
    {
        "id": "D1",
        "name": "Dr. Arun",
        "specialty": "Cardiology",
        "qualification": "MD, DM Cardiology",
    },
    {
        "id": "D2",
        "name": "Dr. Priya",
        "specialty": "Dermatology",
        "qualification": "MD Dermatology",
    },
    {
        "id": "D3",
        "name": "Dr. Rahul",
        "specialty": "Orthopedics",
        "qualification": "MS Orthopedics",
    },
    {
        "id": "D4",
        "name": "Dr. Sneha",
        "specialty": "Cardiology",
        "qualification": "MD, DM Cardiology",
    },
    {
        "id": "D5",
        "name": "Dr. Vikram",
        "specialty": "General Medicine",
        "qualification": "MD General Medicine",
    },
]

# ── Available Slots ────────────────────────────────────────────────────
# Maps doctor ID → list of available time slots.
# When a slot is booked, it gets removed from this list.
AVAILABLE_SLOTS = {
    "D1": ["09:00", "10:30", "14:00", "16:00"],
    "D2": ["10:00", "11:30", "15:00"],
    "D3": ["08:30", "11:00", "13:30", "17:00"],
    "D4": ["09:30", "12:00", "15:30"],
    "D5": ["09:00", "10:00", "11:00", "14:00", "16:00"],
}

# ── Booked Appointments ───────────────────────────────────────────────
# Maps appointment ID → appointment details.
# Starts empty. Gets populated when the book_appointment tool is called.
# This is a mutable dict — tools will add/remove entries at runtime.
APPOINTMENTS = {}

# ── Counter for generating unique appointment IDs ──────────────────────
# Simple incrementing counter. In a real system, you'd use UUIDs.
_appointment_counter = {"value": 0}


def get_next_appointment_id() -> str:
    """Generate the next unique appointment ID (e.g., 'APT-1', 'APT-2')."""
    _appointment_counter["value"] += 1
    return f"APT-{_appointment_counter['value']}"
