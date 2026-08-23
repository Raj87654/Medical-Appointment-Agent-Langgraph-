"""
nodes.py — Graph Node Functions
=================================

LANGGRAPH CONCEPT: Nodes
-------------------------
WHAT: A node is a Python function that:
      1. Receives the current graph state as input
      2. Performs some work (LLM call, tool call, data processing)
      3. Returns a dictionary with state updates

WHY:  Nodes are the "workers" of the graph. Each node handles one
      specific responsibility. By splitting logic into separate nodes,
      we get a clear, modular pipeline that's easy to understand and debug.

WHERE: Nodes are registered with the graph via `graph.add_node("name", function)`.

WHAT HAPPENS IF WE REMOVE IT:
      Without nodes, the graph has nothing to execute. Removing a node
      breaks the edge chain and the graph will fail to compile or run.

IMPORTANT RULE:
      A node function MUST return a dictionary. The keys in that dictionary
      correspond to fields in the state. LangGraph merges the returned dict
      into the existing state. Fields NOT returned remain unchanged.

      Example:
        return {"final_response": "Hello!"}
        # This updates ONLY `final_response`. All other fields stay the same.
        # For `messages`, the reducer handles the merge (append, not replace).
"""

from langchain_core.messages import AIMessage, HumanMessage
from state import AppointmentState
from config import get_llm


# ══════════════════════════════════════════════════════════════════════
# NODE: input_node
# ══════════════════════════════════════════════════════════════════════
def input_node(state: AppointmentState) -> dict:
    """
    The first node in the graph. Captures the user's message.

    This node:
    1. Reads the latest message from state["messages"]
    2. Extracts the text content
    3. Stores it in state["user_request"] for easy access by other nodes

    WHY a separate input node?
    - Keeps the entry point clean and consistent
    - Other nodes can read `user_request` directly instead of parsing messages
    - Makes the graph flow explicit: user input always enters through here
    """
    # Get the last message (which is the user's latest input)
    messages = state.get("messages", [])
    if messages:
        last_message = messages[-1]
        # Handle both HumanMessage objects and raw strings
        user_text = (
            last_message.content
            if hasattr(last_message, "content")
            else str(last_message)
        )
    else:
        user_text = ""

    # Return state updates — only the fields we want to change
    return {"user_request": user_text}


# ══════════════════════════════════════════════════════════════════════
# NODE: intent_classifier (PHASE 2)
# ══════════════════════════════════════════════════════════════════════
def intent_classifier(state: AppointmentState) -> dict:
    """
    Analyzes the user_request and extracts the intent and entities.
    Normally uses `llm.with_structured_output(IntentClassification)`.
    Since we are in MOCK MODE, we simulate this with simple rules.
    """
    user_request = state.get("user_request", "").lower()
    
    intent = "GENERAL_QUERY"
    specialty = None
    
    if "book" in user_request:
        intent = "BOOK_APPOINTMENT"
    elif "cancel" in user_request:
        intent = "CANCEL_APPOINTMENT"
    elif "available" in user_request or "tomorrow" in user_request:
        intent = "CHECK_AVAILABILITY"
    elif "need" in user_request or "find" in user_request or "want" in user_request:
        intent = "FIND_DOCTOR"
        
    # Extract mock specialty if present
    if "cardio" in user_request:
        specialty = "Cardiology"
    elif "derma" in user_request:
        specialty = "Dermatology"
        
    # Return updates to the state
    return {
        "intent": intent,
        "specialty": specialty
    }


from langgraph.types import interrupt
import tools

# ══════════════════════════════════════════════════════════════════════
# NODE: find_doctor
# ══════════════════════════════════════════════════════════════════════
def find_doctor(state: AppointmentState) -> dict:
    specialty = state.get("specialty")
    if not specialty:
        return {"final_response": "What kind of specialist are you looking for?"}
        
    doctors = tools.find_doctors.invoke(specialty)
    if not doctors:
        return {"final_response": f"I'm sorry, we don't have any {specialty} specialists."}
        
    doc = doctors[0]
    return {
        "selected_doctor": doc,
        "final_response": f"I found {doc['name']}, a {doc['specialty']}. Would you like to check their availability?"
    }

# ══════════════════════════════════════════════════════════════════════
# NODE: check_availability
# ══════════════════════════════════════════════════════════════════════
def check_availability(state: AppointmentState) -> dict:
    doc = state.get("selected_doctor")
    if not doc:
        # Fallback if no doctor selected yet
        # We simulate finding one first
        doctors = tools.find_doctors.invoke("Cardiology")
        doc = doctors[0]
        
    slots = tools.check_availability.invoke(doc["id"])
    
    return {
        "selected_doctor": doc,
        "available_slots": slots,
        "final_response": f"Dr. {doc['name']} has the following slots available tomorrow: {', '.join(slots)}. Which one would you like to book?"
    }

# ══════════════════════════════════════════════════════════════════════
# NODE: booking_workflow
# ══════════════════════════════════════════════════════════════════════
def booking_workflow(state: AppointmentState) -> dict:
    doc = state.get("selected_doctor")
    slots = state.get("available_slots", [])
    user_request = state.get("user_request", "")
    
    if not doc:
        return {"final_response": "Which doctor would you like to book with?"}
        
    # Mock extraction of time
    selected_time = None
    for slot in slots:
        if slot in user_request:
            selected_time = slot
            break
            
    if not selected_time:
        return {"final_response": "Please specify one of the available time slots."}
        
    # We have enough info, prepare for confirmation
    return {
        "selected_slot": selected_time,
        "requires_confirmation": True
    }

# ══════════════════════════════════════════════════════════════════════
# NODE: human_confirmation (PHASE 7 - HITL)
# ══════════════════════════════════════════════════════════════════════
def human_confirmation(state: AppointmentState) -> dict:
    """
    Interrupts the graph to ask the human for confirmation.
    """
    doc = state.get("selected_doctor")
    time = state.get("selected_slot")
    
    # 1. Pause execution!
    # The graph will wait here until resumed with Command(resume="CONFIRM"/"CANCEL")
    human_decision = interrupt({
        "question": f"Please confirm your appointment with {doc['name']} tomorrow at {time}. Type CONFIRM or CANCEL:"
    })
    
    # 2. Resumes here
    return {"human_decision": human_decision}

# ══════════════════════════════════════════════════════════════════════
# NODE: execute_booking
# ══════════════════════════════════════════════════════════════════════
def execute_booking(state: AppointmentState) -> dict:
    doc = state.get("selected_doctor")
    time = state.get("selected_slot")
    
    try:
        apt_id = tools.book_appointment.invoke({
            "doctor_id": doc["id"], 
            "date": "tomorrow", 
            "time": time
        })
        return {
            "appointment_status": "confirmed",
            "final_response": f"Success! Your appointment {apt_id} with {doc['name']} at {time} is confirmed."
        }
    except Exception as e:
        return {"final_response": f"Failed to book: {str(e)}"}

# ══════════════════════════════════════════════════════════════════════
# NODE: cancel_pending
# ══════════════════════════════════════════════════════════════════════
def cancel_pending(state: AppointmentState) -> dict:
    return {"final_response": "Booking cancelled. Let me know if you need anything else."}

# ══════════════════════════════════════════════════════════════════════
# NODE: cancellation_workflow
# ══════════════════════════════════════════════════════════════════════
def cancellation_workflow(state: AppointmentState) -> dict:
    # Just grab an ID if provided
    user_request = state.get("user_request", "")
    apt_id = None
    if "APT-" in user_request:
        apt_id = [word for word in user_request.split() if "APT-" in word][0]
        
    if not apt_id:
        return {"final_response": "Please provide your appointment ID to cancel (e.g. APT-1)."}
        
    result = tools.cancel_appointment.invoke(apt_id)
    return {"final_response": result}

# ══════════════════════════════════════════════════════════════════════
# NODE: general_response
# ══════════════════════════════════════════════════════════════════════
def general_response(state: AppointmentState) -> dict:
    return {"final_response": "[general_response node] I can help you find doctors or book appointments. How can I assist you today?"}

# ══════════════════════════════════════════════════════════════════════
# NODE: response_node
# ══════════════════════════════════════════════════════════════════════
def response_node(state: AppointmentState) -> dict:
    """
    The last node in the graph. Takes the final_response generated by
    the specific workflow nodes and adds it to the conversation history.
    """
    final_text = state.get("final_response", "I'm not sure how to respond.")

    return {
        # Add the AI's response to the conversation history
        # The `add_messages` reducer will APPEND this, not replace
        "messages": [AIMessage(content=final_text)],
    }
