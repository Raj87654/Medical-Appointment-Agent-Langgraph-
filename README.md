# 🏥 Medical Appointment Agent using LangGraph

An educational **AI-powered Medical Appointment Agent** built to learn and demonstrate the core concepts of **LangGraph, LangChain, Pydantic, and LLM-based agent workflows**.

This project was developed as a **self-learning project** to understand how conversational AI agents can maintain state, make decisions, validate structured information, and execute multi-step workflows using LangGraph.

> ⚠️ **Educational Project:** This application is intended for learning and experimentation. It is not a real medical service and should not be used for actual medical appointments or healthcare decisions.

---

## 🎯 Project Objective

The main goal of this project is to understand how to build a **stateful conversational AI agent** using LangGraph.

Instead of creating a simple chatbot that responds to messages independently, this project demonstrates how an agent can:

* Understand user requests
* Maintain conversation state
* Collect appointment information
* Validate user-provided information
* Make workflow decisions
* Handle missing information
* Move through multiple steps
* Confirm an appointment
* Manage the overall conversation using a graph-based workflow

---

## 🧠 Technologies Used

| Technology       | Purpose                                      |
| ---------------- | -------------------------------------------- |
| **Python**       | Core programming language                    |
| **LangGraph**    | Building the stateful agent workflow         |
| **LangChain**    | LLM integration and agent components         |
| **Pydantic**     | Structured data validation                   |
| **LLM**          | Natural-language understanding and responses |
| **uv / pip**     | Python dependency management                 |
| **Git & GitHub** | Version control and project hosting          |

---

## 🏗️ Architecture

The application follows a graph-based architecture where each stage of the appointment workflow is represented as a node.

```text
                    ┌──────────────────┐
                    │   User Message   │
                    └────────┬─────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │   Agent / LLM Node  │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │ Collect Information │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │ Validate Information│
                  └──────────┬──────────┘
                             │
                     ┌───────┴───────┐
                     │               │
                 Missing           Valid
                  Data               │
                     │               ▼
                     │      ┌─────────────────┐
                     │      │ Continue / Book │
                     │      └────────┬────────┘
                     │               │
                     └───────────────┤
                                     ▼
                           ┌──────────────────┐
                           │ Appointment      │
                           │ Confirmation     │
                           └──────────────────┘
```

The graph controls how the conversation moves from one stage to another based on the current state.

---

## 🔑 LangGraph Concepts Demonstrated

This project was primarily created to gain practical experience with important LangGraph concepts.

### 1. State

The agent maintains information throughout the conversation using a shared state.

For example:

```python
{
    "patient_name": "...",
    "doctor": "...",
    "date": "...",
    "time": "...",
    "reason": "..."
}
```

This allows information collected in one step to be available to subsequent nodes.

---

### 2. Nodes

Individual functions are used as nodes in the graph.

Each node performs a specific task such as:

* Processing user input
* Collecting information
* Validating data
* Generating responses
* Confirming the appointment

---

### 3. Edges

Edges determine how the workflow moves from one node to another.

```text
Node A → Node B → Node C
```

This creates a predictable execution flow for the agent.

---

### 4. Conditional Edges

The workflow can make decisions based on the current state.

For example:

```text
             Validate
                │
        ┌───────┴────────┐
        │                │
    Information       Information
      missing             valid
        │                │
        ▼                ▼
     Ask User          Continue
```

This demonstrates how LangGraph can be used to build dynamic workflows.

---

### 5. Human-in-the-Loop Interaction

The conversational nature of the application allows the user to provide missing information during the workflow.

The agent can pause the logical flow, ask the user for additional information, and continue once the required information is available.

---

### 6. Structured Output

**Pydantic** models are used to represent structured appointment information and validate the data being passed through the workflow.

Example:

```python
class Appointment(BaseModel):
    patient_name: str
    doctor: str
    date: str
    time: str
```

This helps maintain predictable data structures instead of relying entirely on free-form text.

---

### 7. Tool / Function Integration

The project demonstrates how an agent workflow can be connected with Python functions/tools to perform specific tasks instead of relying only on the LLM's generated text.

---

### 8. Conversation Flow

The agent maintains context between messages so that the user does not need to repeatedly provide the same information.

For example:

```text
User: I want to book an appointment.

Agent: Sure. What is your name?

User: Rajkumar.

Agent: Which doctor would you like to consult?

User: Dr. Kumar.

Agent: What date would you prefer?
```

The previously collected information remains part of the agent state.

---

## 📂 Project Structure

```text
Medical-Appointment-Agent-Langgraph/
│
├── src/
│   └── ...
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── ...
```

> The exact structure may evolve as the project is extended during the learning process.

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Raj87654/Medical-Appointment-Agent-Langgraph-.git
```

```bash
cd Medical-Appointment-Agent-Langgraph-
```

### 2. Create the environment

If using `uv`:

```bash
uv sync
```

Or install the required dependencies using your preferred Python environment.

---

## 🔐 Environment Variables

Create a `.env` file in the project directory and add the required API credentials.

Example:

```env
OPENAI_API_KEY=your_api_key_here
```

**Never commit your `.env` file or API keys to GitHub.**

A `.env.example` file can be used to document the required environment variables without exposing secret credentials.

---

## ▶️ Running the Project

After installing the dependencies and configuring the environment variables, run the application using the project's Python entry point.

For example:

```bash
python main.py
```

> The exact command may vary depending on the current project structure.

---

## 💬 Example Conversation

```text
User:
I want to book a medical appointment.

Agent:
Sure! May I know your name?

User:
Rajkumar.

Agent:
Which doctor would you like to consult?

User:
Dr. Kumar.

Agent:
What date would you prefer?

User:
Tomorrow.

Agent:
What time would you prefer?

User:
10 AM.

Agent:
Here is your appointment information:

Patient: Rajkumar
Doctor: Dr. Kumar
Date: Tomorrow
Time: 10 AM

Would you like to confirm the appointment?

User:
Yes.

Agent:
Your appointment has been confirmed.
```

The conversation demonstrates how the agent collects information incrementally while maintaining state.

---

## 📚 What I Learned

This project helped me understand the difference between a traditional chatbot and a **stateful AI agent workflow**.

### Key learning outcomes:

* Understanding **LangGraph fundamentals**
* Building graph-based agent workflows
* Managing agent state
* Creating nodes and edges
* Implementing conditional routing
* Working with structured data
* Using Pydantic for validation
* Integrating LLMs with application logic
* Handling multi-turn conversations
* Designing modular agent workflows
* Understanding how AI agents can combine LLM reasoning with deterministic application logic

---

## 🚀 Future Improvements

Possible future improvements include:

* 🗄️ Database integration for storing appointments
* 👨‍⚕️ Doctor availability management
* 📅 Real-time appointment scheduling
* 🔔 Appointment reminders
* 🔐 User authentication
* 🧠 Persistent conversation memory
* 🌐 Web interface
* 🎙️ Voice-based appointment booking
* 🌍 Multi-language support
* 🏥 Integration with real healthcare systems

---

## 🎓 Purpose of the Project

This project was created as part of my **self-learning journey in Generative AI and AI Agents**.

The primary focus was not on building a production-ready healthcare application, but on gaining hands-on experience with **LangGraph's architecture and agentic workflows**.

---

## 👨‍💻 Author

**Rajkumar M**

