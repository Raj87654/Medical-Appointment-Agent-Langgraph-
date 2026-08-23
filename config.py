"""
config.py — LLM Configuration (MOCK MODE)
===========================================

Centralizes LLM initialization.
Currently configured to use a Mock LLM to avoid API costs,
while still allowing us to demonstrate all LangGraph concepts.
"""

class MockLLM:
    """A simple mock to simulate LLM responses without needing an API key."""
    def invoke(self, prompt: str):
        class MockResponse:
            def __init__(self, content):
                self.content = content
        return MockResponse(f"[MOCK AI] I processed your request.")

def get_llm():
    """Returns a Mock LLM instead of ChatOpenAI."""
    return MockLLM()
