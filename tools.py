import mock_data
from langchain_core.tools import tool

@tool
def find_doctors(specialty: str) -> list:
    """Search for doctors by specialty."""
    results = []
    if not specialty:
        return results
    for doctor in mock_data.DOCTORS:
        if doctor["specialty"].lower() == specialty.lower():
            results.append(doctor)
    return results

@tool
def check_availability(doctor_id: str, date: str = "tomorrow") -> list:
    """Check available time slots for a given doctor."""
    return mock_data.AVAILABLE_SLOTS.get(doctor_id, [])

@tool
def book_appointment(doctor_id: str, date: str, time: str) -> str:
    """Book an appointment and return the new appointment ID."""
    # Ensure slot is available
    slots = mock_data.AVAILABLE_SLOTS.get(doctor_id, [])
    if time not in slots:
        raise ValueError(f"Time slot {time} is not available for doctor {doctor_id}")
        
    # Remove the slot
    slots.remove(time)
    
    # Create appointment
    apt_id = mock_data.get_next_appointment_id()
    
    # Find doctor name
    doctor_name = next((d["name"] for d in mock_data.DOCTORS if d["id"] == doctor_id), "Unknown Doctor")
    
    mock_data.APPOINTMENTS[apt_id] = {
        "id": apt_id,
        "doctor_id": doctor_id,
        "doctor_name": doctor_name,
        "date": date,
        "time": time,
        "status": "confirmed"
    }
    return apt_id

@tool
def cancel_appointment(appointment_id: str) -> str:
    """Cancel an existing appointment and restore the slot."""
    if appointment_id not in mock_data.APPOINTMENTS:
        return "Appointment not found."
        
    apt = mock_data.APPOINTMENTS[appointment_id]
    if apt["status"] == "cancelled":
        return "Appointment was already cancelled."
        
    # Restore the slot
    doc_id = apt["doctor_id"]
    if doc_id in mock_data.AVAILABLE_SLOTS:
        mock_data.AVAILABLE_SLOTS[doc_id].append(apt["time"])
        mock_data.AVAILABLE_SLOTS[doc_id].sort()
        
    apt["status"] = "cancelled"
    return f"Successfully cancelled appointment {appointment_id}."
