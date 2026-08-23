from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from state import AppointmentState
from nodes import (
    input_node, 
    intent_classifier, 
    find_doctor,
    check_availability,
    booking_workflow,
    cancellation_workflow,
    general_response,
    response_node,
    human_confirmation,
    execute_booking,
    cancel_pending
)


def route_by_intent(state: AppointmentState) -> str:
    """
    Routing function that decides the next node based on the intent.
    """
    intent = state.get("intent")
    
    if intent == "FIND_DOCTOR":
        return "find_doctor"
    elif intent == "CHECK_AVAILABILITY":
        return "check_availability"
    elif intent == "BOOK_APPOINTMENT":
        return "booking_workflow"
    elif intent == "CANCEL_APPOINTMENT":
        return "cancellation_workflow"
    else:
        return "general_response"
def route_after_confirmation(state: AppointmentState) -> str:
    """
    Routes based on the human's decision.
    """
    decision = state.get("human_decision")
    if decision == "CONFIRM":
        return "execute_booking"
    else:
        return "cancel_pending"

def route_from_booking(state: AppointmentState) -> str:
    """
    Routes from booking_workflow to either confirmation or response.
    """
    if state.get("requires_confirmation"):
        return "human_confirmation"
    return "response_node"

def build_graph():
    """
    Build and compile the appointment agent graph with checkpointer for memory.
    """

    # ── Step 1: Create the graph builder ──────────────────────────────
    builder = StateGraph(AppointmentState)

    # ── Step 2: Add nodes ─────────────────────────────────────────────
    builder.add_node("input_node", input_node)
    builder.add_node("intent_classifier", intent_classifier)
    builder.add_node("find_doctor", find_doctor)
    builder.add_node("check_availability", check_availability)
    builder.add_node("booking_workflow", booking_workflow)
    builder.add_node("cancellation_workflow", cancellation_workflow)
    builder.add_node("general_response", general_response)
    builder.add_node("human_confirmation", human_confirmation)
    builder.add_node("execute_booking", execute_booking)
    builder.add_node("cancel_pending", cancel_pending)
    builder.add_node("response_node", response_node)

    # ── Step 3: Add edges ─────────────────────────────────────────────
    # START → input_node → intent_classifier
    builder.add_edge(START, "input_node")
    builder.add_edge("input_node", "intent_classifier")
    
    # Conditional edge: From intent_classifier, route dynamically based on intent
    builder.add_conditional_edges(
        "intent_classifier",
        route_by_intent,
        {
            # Return value -> Next Node Name
            "find_doctor": "find_doctor",
            "check_availability": "check_availability",
            "booking_workflow": "booking_workflow",
            "cancellation_workflow": "cancellation_workflow",
            "general_response": "general_response",
        }
    )
    
    # booking_workflow goes to human_confirmation only if info is complete
    builder.add_edge("find_doctor", "response_node")
    builder.add_edge("check_availability", "response_node")
    builder.add_edge("cancellation_workflow", "response_node")
    builder.add_edge("general_response", "response_node")
    
    # Conditional edge from booking_workflow
    builder.add_conditional_edges(
        "booking_workflow",
        route_from_booking,
        {
            "human_confirmation": "human_confirmation",
            "response_node": "response_node"
        }
    )
    
    # Conditional edge from human_confirmation
    builder.add_conditional_edges(
        "human_confirmation",
        route_after_confirmation,
        {
            "execute_booking": "execute_booking",
            "cancel_pending": "cancel_pending"
        }
    )
    
    builder.add_edge("execute_booking", "response_node")
    builder.add_edge("cancel_pending", "response_node")
    
    # response_node → END
    builder.add_edge("response_node", END)

    # ── Step 4: Compile with Checkpointer (PHASE 6) ───────────────────
    # Adding MemorySaver enables checkpointing across multiple invokes
    memory = MemorySaver()
    graph = builder.compile(checkpointer=memory)

    return graph



# ── Quick visualization (if you run this file directly) ──────────────
if __name__ == "__main__":
    graph = build_graph()
    # Print the graph structure
    print("Graph built successfully!")
    print(f"Nodes: {list(graph.nodes.keys())}")
