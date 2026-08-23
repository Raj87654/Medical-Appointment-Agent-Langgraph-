"""
state.py — LangGraph State Definition
======================================

LANGGRAPH CONCEPT: State Management
------------------------------------
WHAT: State is a TypedDict that defines ALL the data flowing through the graph.
      Every node reads from and writes to this shared state object.

WHY:  LangGraph needs a single, typed schema so that:
      - Every node knows what data is available
      - The graph can track changes between steps
      - Checkpointing can save/restore the entire state

WHERE: This state is passed to StateGraph() when building the graph.

WHAT HAPPENS IF WE REMOVE IT:
      Without a state definition, LangGraph has no way to pass data between
      nodes. The graph simply cannot be constructed.


LANGGRAPH CONCEPT: Reducer
---------------------------
WHAT: A reducer is a function that tells LangGraph HOW to merge new values
      into the existing state. By default, LangGraph uses "last-write-wins" —
      the new value completely REPLACES the old value.

      For the `messages` field, we use the `add_messages` reducer, which
      APPENDS new messages to the existing list instead of replacing it.

WHY:  Without a reducer on `messages`, every node that returns a message
      would ERASE all previous messages. The conversation history would be
      lost after each node. With `add_messages`, messages accumulate naturally.

WHERE: The reducer is attached via Python's `Annotated` type hint:
       `messages: Annotated[list, add_messages]`

WHAT HAPPENS IF WE REMOVE IT:
      If you change `Annotated[list, add_messages]` to just `list`,
      then every time a node returns {"messages": [new_msg]}, it will
      REPLACE the entire message list with just [new_msg]. All previous
      conversation history will be gone. Try it and see!

EXAMPLE:
      Without reducer:
        Node A returns {"messages": ["Hello"]}     → state.messages = ["Hello"]
        Node B returns {"messages": ["How can I help?"]} → state.messages = ["How can I help?"]
        # "Hello" is GONE!

      With add_messages reducer:
        Node A returns {"messages": ["Hello"]}     → state.messages = ["Hello"]
        Node B returns {"messages": ["How can I help?"]} → state.messages = ["Hello", "How can I help?"]
        # Both messages are preserved!
"""

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class AppointmentState(TypedDict):
    """
    The complete state for the Medical Appointment Agent graph.

    Every field here is accessible to every node in the graph.
    Nodes read what they need and return updates to the fields they modify.
    """

    # ── Conversation Messages ──────────────────────────────────────────
    # This is the ONLY field with a reducer.
    # `add_messages` ensures new messages are APPENDED, not replaced.
    # This preserves the full conversation history across all nodes.
    messages: Annotated[list, add_messages]

    # ── User Input ─────────────────────────────────────────────────────
    # The raw text of the user's latest message.
    # Updated by input_node on every turn.
    user_request: str

    # ── Intent Classification ──────────────────────────────────────────
    # The classified intent (e.g., "FIND_DOCTOR", "BOOK_APPOINTMENT").
    # Set by the intent_classifier node (added in Phase 2).
    intent: Optional[str]

    # ── Extracted Entities ─────────────────────────────────────────────
    # Information extracted from the user's message by the LLM.
    specialty: Optional[str]          # e.g., "Cardiology"
    selected_doctor: Optional[dict]   # e.g., {"id": "D1", "name": "Dr. Arun", ...}
    preferred_date: Optional[str]     # e.g., "tomorrow", "2026-08-24"
    selected_slot: Optional[str]      # e.g., "10:30"

    # ── Availability & Booking ─────────────────────────────────────────
    available_slots: Optional[list]   # Slots returned by check_availability tool
    appointment_status: Optional[str] # "pending", "confirmed", "cancelled"

    # ── Human-in-the-Loop ──────────────────────────────────────────────
    # Whether the current action needs human confirmation before proceeding.
    requires_confirmation: bool
    # The human's decision after being prompted ("CONFIRM" or "CANCEL").
    human_decision: Optional[str]

    # ── Output ─────────────────────────────────────────────────────────
    # The final text response to show to the user.
    final_response: str
