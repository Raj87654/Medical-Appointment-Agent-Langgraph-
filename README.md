# Medical Appointment Agent (LangGraph Demo)

This is a small, educational project designed to demonstrate core LangGraph concepts through a conversational Medical Appointment Agent. 

> **Note:** This project runs in **Mock Mode**. It does not require an OpenAI API key. The intent classification and tool execution are simulated locally to allow learning without API costs.

## Project Overview

The agent handles requests like:
- "I want to see a cardiologist."
- "Are there any cardiology appointments tomorrow?"
- "Book the 10:30 AM slot."
- "Cancel my appointment."

It uses a stateful graph to parse intents, extract data, route to specific tools, remember context, and pause for human confirmation before booking.

## Quick Start

1. Ensure you have Python 3.10+ installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the CLI:
   ```bash
   python main.py
   ```

## Architecture

```mermaid
graph TD
    START(["__start__"]) --> input_node["input_node"]
    input_node --> intent_classifier["intent_classifier"]
    
    intent_classifier --> router{"route_by_intent<br/>(Conditional Edge)"}
    
    router -->|FIND_DOCTOR| find_doctor["find_doctor"]
    router -->|CHECK_AVAILABILITY| check_availability["check_availability"]
    router -->|BOOK_APPOINTMENT| booking_workflow["booking_workflow"]
    router -->|CANCEL_APPOINTMENT| cancellation_workflow["cancellation_workflow"]
    router -->|GENERAL_QUERY| general_response["general_response"]
    
    find_doctor --> response_node["response_node"]
    check_availability --> response_node
    cancellation_workflow --> response_node
    general_response --> response_node
    
    booking_workflow --> human_confirmation["human_confirmation<br/>(HITL)"]
    
    human_confirmation --> route_confirm{"route_after_confirmation"}
    route_confirm -->|CONFIRM| execute_booking["execute_booking"]
    route_confirm -->|CANCEL| cancel_pending["cancel_pending"]
    
    execute_booking --> response_node
    cancel_pending --> response_node
    
    response_node --> END(["__end__"])
```

## LangGraph Concepts Mastered

1. **State (`state.py`)**: A `TypedDict` defining all data flowing through the graph. Every node reads and writes to it.
2. **Reducer (`add_messages`)**: Tells LangGraph to *append* new messages instead of replacing the entire list.
3. **Nodes (`nodes.py`)**: Python functions that receive the state, do work, and return updates.
4. **Edges (`graph.py`)**: The wires connecting nodes (e.g., `START → input_node`).
5. **Graph Flow (`graph.py`)**: The `StateGraph` object compiling nodes and edges into a runnable state machine.
6. **Conditional Edges**: Dynamic routing based on state. The `route_by_intent` function acts as the "brain".
7. **Dynamic Routing**: Sending users to specific paths (`find_doctor`, `booking_workflow`) rather than a single linear chain.
8. **Tool Calling (`tools.py`)**: Connecting nodes to external systems (or in this case, in-memory `mock_data.py`).
9. **Memory (`memory.py`)**: Using `MemorySaver` checkpointer and `thread_id` to remember context across conversation turns.
10. **Human-in-the-Loop (`nodes.py`)**: Using `interrupt()` to pause the Python execution graph entirely.
11. **Resume (`main.py`)**: Catching the `GraphInterrupt` error and resuming execution using `Command(resume=...)` after the human provides input.

## Example Conversation

```text
You: I want a cardiologist
Agent: I found Dr. Arun, a Cardiology. Would you like to check their availability?

You: Is he available tomorrow?
Agent: Dr. Dr. Arun has the following slots available tomorrow: 09:00, 10:30, 14:00, 16:00. Which one would you like to book?

You: Book the 10:30 slot

[SYSTEM PAUSED] Please confirm your appointment with Dr. Arun tomorrow at 10:30. Type CONFIRM or CANCEL:
Human [CONFIRM/CANCEL]: CONFIRM

Agent: Success! Your appointment APT-1 with Dr. Arun at 10:30 is confirmed.
```
