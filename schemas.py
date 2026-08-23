from typing import Optional, Literal
from pydantic import BaseModel, Field

class IntentClassification(BaseModel):
    """
    Schema for extracting intent and entities from user input.
    Normally populated by the LLM using `with_structured_output`.
    """
    intent: Literal[
        "FIND_DOCTOR", 
        "CHECK_AVAILABILITY", 
        "BOOK_APPOINTMENT", 
        "CANCEL_APPOINTMENT", 
        "GENERAL_QUERY",
        "UNKNOWN"
    ] = Field(description="The primary intent of the user's message.")
    
    specialty: Optional[str] = Field(default=None, description="The medical specialty requested.")
    doctor_name: Optional[str] = Field(default=None, description="The name of the doctor.")
    date: Optional[str] = Field(default=None, description="The preferred date.")
    time: Optional[str] = Field(default=None, description="The preferred time slot.")
    appointment_id: Optional[str] = Field(default=None, description="The ID of the appointment to cancel.")
