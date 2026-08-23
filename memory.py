"""
memory.py — LangGraph Memory / Checkpointing
==============================================

LANGGRAPH CONCEPT: Memory & Checkpointing
-----------------------------------------
WHAT: LangGraph uses a "Checkpointer" (like MemorySaver or SqliteSaver) 
      to save the state of the graph after every node execution.

WHY:  Memory allows the agent to:
      1. Remember past conversation turns (multi-turn memory).
      2. Pause execution (interrupt) and resume exactly where it left off.
      
WHERE: It is attached during compilation: `graph = builder.compile(checkpointer=MemorySaver())`
       Then, when invoking, we pass a `thread_id` to tell it WHICH conversation to load:
       `graph.invoke(state, config={"configurable": {"thread_id": "user1"}})`

WHAT HAPPENS IF WE REMOVE IT:
      Without a checkpointer, the graph starts from scratch every time you call `.invoke()`.
      It would forget everything said previously, and it could not pause for Human-in-the-Loop.
"""
# We don't actually need much code here because MemorySaver is imported directly
# from langgraph.checkpoint.memory in graph.py. This file exists for educational purposes.

