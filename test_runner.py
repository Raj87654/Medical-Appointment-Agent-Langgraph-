inputs = [
    "I want a cardiologist",
    "Is Dr. Arun available tomorrow?",
    "I want to book an appointment",
    "I need to cancel my appointment",
    "Hello there",
    "quit"
]

import sys
sys.stdin = open("test_inputs.txt", "r")
from main import main
main()
