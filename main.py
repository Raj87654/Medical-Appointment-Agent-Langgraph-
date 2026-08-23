"""
main.py — CLI Entry Point
===========================

This is the entry point for the Medical Appointment Agent.

Phase 1: Simple conversation loop.
- Takes user input
- Passes it through the graph (input_node → response_node)
- Prints the response
- Loops until user types 'quit' or 'exit'
"""

from langchain_core.messages import HumanMessage
from langgraph.types import Command
from langgraph.errors import GraphInterrupt
from graph import build_graph

def main():
    """Run the Medical Appointment Agent CLI."""

    print("=" * 60)
    print("  Medical Appointment Agent (Phase 4-8: Full Workflow)")
    print("  Type 'quit' or 'exit' to stop.")
    print("=" * 60)
    print()

    graph = build_graph()
    
    # Thread ID enables conversation memory (Phase 6)
    config = {"configurable": {"thread_id": "user_session_1"}}
    
    # Track if we are currently interrupted
    is_interrupted = False

    while True:
        try:
            if not is_interrupted:
                user_input = input("You: ").strip()
            else:
                user_input = input("Human [CONFIRM/CANCEL]: ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if not user_input:
            continue

        try:
            if is_interrupted:
                # PHASE 7: Resume the graph with the human's decision
                result = graph.invoke(Command(resume=user_input), config=config)
                is_interrupted = False
            else:
                # Standard invoke
                initial_state = {"messages": [HumanMessage(content=user_input)], "user_request": user_input}
                result = graph.invoke(initial_state, config=config)
                
            # Check if the graph was paused via interrupt()
            current_state = graph.get_state(config)
            if current_state.tasks and current_state.tasks[0].interrupts:
                # We hit an interrupt!
                interrupt_data = current_state.tasks[0].interrupts[0].value
                print(f"\n[SYSTEM PAUSED] {interrupt_data['question']}\n")
                is_interrupted = True
            else:
                # No interrupt, print the final response
                final_response = result.get("final_response", "")
                print(f"\nAgent: {final_response}\n")
            
        except Exception as e:
            print(f"\nError running graph: {e}\n")

if __name__ == "__main__":
    main()
