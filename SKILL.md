---
name: google-adk-assistant
description: Skill for building AI agents using Google's Agent Development Kit (ADK). Helps scaffold, develop, debug, and deploy ADK-based agents in Python, TypeScript, Go, or Java. Activates when users mention ADK, Google agent, multi-agent system, adk agent, adk web, google.adk, or want to create production-ready AI agents with the Google ecosystem. Provides code generation, architectural guidance, best practices, and deployment strategies for single and multi-agent systems.
---

# Google ADK Agent Builder — Antigravity Skill

This skill teaches the AI assistant how to help users build, debug, and deploy AI agents using **Google's Agent Development Kit (ADK)** — an open-source framework for developing intelligent AI agents and multi-agent systems.

---

## When to Use This Skill

Activate this skill when the user:

✅ **Wants to build a Google ADK agent**
- "Create an ADK agent for ..."
- "Build a Google agent that ..."
- "Help me set up an ADK project"
- "I want to use google-adk to ..."

✅ **Mentions ADK-related concepts**
- "How do I use `google.adk.agents`?"
- "Set up an agent with tools using ADK"
- "Create a multi-agent system with ADK"
- "Use SequentialAgent / ParallelAgent / LoopAgent"

✅ **Asks about agent orchestration patterns**
- "I need a pipeline agent"
- "How to coordinate multiple agents?"
- "Build an agent hierarchy"
- "Agent delegation in ADK"

✅ **Wants to deploy or test agents**
- "Run my agent with `adk web`"
- "Deploy my agent to Vertex AI"
- "Deploy to Cloud Run / Docker"
- "Evaluate my agent"

---

## Google ADK Overview

### What is ADK?

**Agent Development Kit (ADK)** is Google's open-source framework designed to make agent development feel more like software development. It provides:

- **Multi-Agent Architecture** — Build modular agent hierarchies
- **Model Flexibility** — Works with Gemini, Vertex AI, and via LiteLLM: Anthropic, Meta, Mistral, etc.
- **Rich Tool Ecosystem** — Pre-built tools (Google Search, Code Exec, RAG), custom functions, 3rd-party integrations
- **Workflow Agents** — SequentialAgent, ParallelAgent, LoopAgent for deterministic orchestration
- **Deployment Ready** — Local, Docker, Cloud Run, Vertex AI Agent Engine
- **Built-in Evaluation** — Test agent performance with predefined test cases
- **Streaming Support** — Bidirectional audio/video streaming

### Supported Languages

| Language   | Package                     | Install Command                          |
|------------|-----------------------------|------------------------------------------|
| Python     | `google-adk`                | `pip install google-adk`                 |
| TypeScript | `@google/adk`               | `npm install @google/adk`                |
| Go         | `google.golang.org/adk`     | `go get google.golang.org/adk`           |
| Java       | `com.google.adk:google-adk` | Maven/Gradle dependency (v0.5.0+)        |

---

## PHASE 1: Project Setup & Scaffolding

### 1.1 Python Project Structure

The standard ADK Python project structure:

```
parent_folder/
├── my_agent/
│   ├── __init__.py          # Must import agent module
│   ├── agent.py             # Agent definition with root_agent
│   └── tools.py             # Optional: custom tool functions
├── .env                     # API keys and configuration
├── requirements.txt         # Dependencies
└── tests/
    └── test_agent.py        # Agent tests
```

**Critical files:**

#### `__init__.py`
```python
from . import agent
```

#### `agent.py` (Minimal Example)
```python
from google.adk.agents import Agent

def my_tool(query: str) -> dict:
    """Tool description used by the LLM to decide when to call this tool.

    Args:
        query (str): The search query.

    Returns:
        dict: status and result or error msg.
    """
    return {"status": "success", "result": f"Processed: {query}"}

root_agent = Agent(
    name="my_agent",
    model="gemini-2.0-flash",
    description="A helpful agent that processes queries.",
    instruction=(
        "You are a helpful agent. Use the my_tool function "
        "to process user queries and return useful results."
    ),
    tools=[my_tool],
)
```

#### `.env`
```bash
# Option 1: Google AI Studio (simplest)
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your-api-key-here

# Option 2: Vertex AI (production)
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

### 1.2 TypeScript Project Structure

```
my-adk-agent/
├── src/
│   └── agent.ts             # Agent definition
├── .env                     # API keys
├── package.json
└── tsconfig.json
```

#### `agent.ts`
```typescript
import { Agent } from '@google/adk';

function myTool(query: string): Record<string, string> {
  return { status: "success", result: `Processed: ${query}` };
}

export const rootAgent = new Agent({
  name: 'my_agent',
  model: 'gemini-2.0-flash',
  description: 'A helpful agent that processes queries.',
  instruction: 'You are a helpful agent. Use the myTool function to process user queries.',
  tools: [myTool],
});
```

#### `tsconfig.json`
```json
{
  "compilerOptions": {
    "target": "es2020",
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "esModuleInterop": true,
    "strict": true,
    "skipLibCheck": true,
    "verbatimModuleSyntax": false
  }
}
```

### 1.3 Running the Agent

```bash
# Navigate to PARENT directory of agent folder
cd parent_folder/

# Launch ADK Web UI (development only)
adk web

# Then open http://localhost:8000 in browser
# Select your agent from the dropdown
```

**Important**: Run `adk web` from the **parent directory** of the agent folder, NOT inside the agent folder itself.

For Windows users encountering `_make_subprocess_transport NotImplementedError`:
```bash
adk web --no-reload
```

---

## PHASE 2: Agent Types & Architecture

### 2.1 Core Agent Types

ADK provides three main agent categories:

#### LLM Agents (`LlmAgent` / `Agent`)

The most common agent type. Uses an LLM as its core reasoning engine.

```python
from google.adk.agents import Agent  # Agent is alias for LlmAgent

agent = Agent(
    name="reasoning_agent",
    model="gemini-2.0-flash",
    description="Agent description for parent/delegation context",
    instruction="Detailed instruction for the agent's behavior",
    tools=[tool1, tool2],          # Custom functions or built-in tools
    sub_agents=[child1, child2],   # Optional sub-agents for delegation
    output_key="result",           # Optional: save output to session state
)
```

**Key Parameters:**

| Parameter       | Description                                                     |
|----------------|-----------------------------------------------------------------|
| `name`         | Unique identifier (snake_case recommended)                      |
| `model`        | LLM model string (e.g., `gemini-2.0-flash`)                   |
| `description`  | Used for agent selection in multi-agent delegation              |
| `instruction`  | System prompt guiding agent behavior                            |
| `tools`        | List of callable functions (tools)                              |
| `sub_agents`   | Child agents for delegation                                     |
| `output_key`   | Key to store agent output in session state                      |

#### Workflow Agents (No LLM)

Deterministic orchestration agents that control execution flow:

**SequentialAgent** — Runs sub-agents one after another:
```python
from google.adk.agents import SequentialAgent, LlmAgent

step1 = LlmAgent(name="fetch_data", model="gemini-2.0-flash",
                  instruction="Fetch data for the query.",
                  output_key="raw_data")

step2 = LlmAgent(name="process_data", model="gemini-2.0-flash",
                  instruction="Process the raw data from {raw_data}.",
                  output_key="processed")

step3 = LlmAgent(name="format_output", model="gemini-2.0-flash",
                  instruction="Format the processed data: {processed}")

pipeline = SequentialAgent(
    name="data_pipeline",
    sub_agents=[step1, step2, step3]
)
```

**ParallelAgent** — Runs sub-agents concurrently:
```python
from google.adk.agents import ParallelAgent, LlmAgent

search_web = LlmAgent(name="web_search", model="gemini-2.0-flash",
                       instruction="Search the web.", output_key="web_results")
search_db = LlmAgent(name="db_search", model="gemini-2.0-flash",
                      instruction="Search the database.", output_key="db_results")
search_docs = LlmAgent(name="doc_search", model="gemini-2.0-flash",
                        instruction="Search documents.", output_key="doc_results")

parallel_search = ParallelAgent(
    name="parallel_search",
    sub_agents=[search_web, search_db, search_docs]
)
```

**LoopAgent** — Repeats sub-agents until a condition is met:
```python
from google.adk.agents import LoopAgent, LlmAgent

refine_step = LlmAgent(name="refine", model="gemini-2.0-flash",
                        instruction="Refine the answer. If quality is good, signal completion.")

loop = LoopAgent(
    name="refinement_loop",
    sub_agents=[refine_step],
    max_iterations=5  # Safety limit
)
```

#### Custom Agents

Extend `BaseAgent` for specialized, non-LLM logic:

```python
from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.genai import types

class ValidationAgent(BaseAgent):
    """Custom agent that validates data without using an LLM."""

    async def _run_async_impl(self, ctx: InvocationContext):
        # Access shared state
        data = ctx.session.state.get("raw_data", "")

        # Custom validation logic
        is_valid = len(data) > 0 and "error" not in data.lower()

        # Store result in state
        ctx.session.state["validation_result"] = {
            "is_valid": is_valid,
            "data_length": len(data)
        }

        # Yield a response event
        yield types.Content(
            role="model",
            parts=[types.Part(text=f"Validation: {'passed' if is_valid else 'failed'}")]
        )
```

### 2.2 Multi-Agent System Patterns

#### Parent-Child Hierarchy (LLM-Driven Delegation)

The LLM parent agent decides which child to delegate to based on `description`.

```python
from google.adk.agents import Agent

# Specialist agents
weather_agent = Agent(
    name="weather_specialist",
    model="gemini-2.0-flash",
    description="Handles weather-related queries. Use for forecasts, conditions, alerts.",
    instruction="You are a weather expert. Provide detailed weather information.",
    tools=[get_weather]
)

calendar_agent = Agent(
    name="calendar_specialist",
    model="gemini-2.0-flash",
    description="Handles calendar and scheduling. Use for appointments, events, reminders.",
    instruction="You manage the user's calendar. Help with scheduling.",
    tools=[get_events, create_event]
)

# Coordinator agent (root)
root_agent = Agent(
    name="personal_assistant",
    model="gemini-2.0-flash",
    description="Personal assistant that coordinates specialists.",
    instruction=(
        "You are a personal assistant. Delegate weather questions to "
        "weather_specialist and scheduling to calendar_specialist."
    ),
    sub_agents=[weather_agent, calendar_agent]
)
```

#### Workflow-Based Multi-Agent Pipeline

```python
from google.adk.agents import SequentialAgent, ParallelAgent, LlmAgent

# Phase 1: Gather data in parallel
gather = ParallelAgent(
    name="gather_phase",
    sub_agents=[
        LlmAgent(name="fetch_market", model="gemini-2.0-flash",
                 instruction="Fetch market data.", output_key="market"),
        LlmAgent(name="fetch_news", model="gemini-2.0-flash",
                 instruction="Fetch relevant news.", output_key="news"),
    ]
)

# Phase 2: Analyze sequentially
analyze = LlmAgent(
    name="analyzer",
    model="gemini-2.0-flash",
    instruction="Analyze market data ({market}) and news ({news}).",
    output_key="analysis"
)

# Phase 3: Generate report
report = LlmAgent(
    name="reporter",
    model="gemini-2.0-flash",
    instruction="Generate a comprehensive report from: {analysis}"
)

# Full pipeline
pipeline = SequentialAgent(
    name="research_pipeline",
    sub_agents=[gather, analyze, report]
)

# Expose as root_agent
root_agent = pipeline
```

---

## PHASE 3: Tools & Integrations

### 3.1 Custom Function Tools

ADK automatically converts Python functions into tools for agents. **Docstrings are critical** — the LLM uses them to decide when and how to call the tool.

```python
def search_database(query: str, limit: int = 10) -> dict:
    """Searches the internal database for matching records.

    Use this tool when the user asks about internal data, records,
    or needs information from the database.

    Args:
        query (str): The search query string.
        limit (int): Maximum number of results to return. Defaults to 10.

    Returns:
        dict: Contains 'status' and 'results' keys.
            - status: 'success' or 'error'
            - results: List of matching records
            - error_message: Present only when status is 'error'
    """
    try:
        # Your database logic here
        results = perform_search(query, limit)
        return {
            "status": "success",
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        return {
            "status": "error",
            "error_message": str(e)
        }
```

**Best Practices for Tool Functions:**

1. **Clear docstrings** — Describe WHEN to use the tool, not just what it does
2. **Type hints** — Always use type hints for parameters and return types
3. **Return dicts** — Return `dict` with `status` field for consistent handling
4. **Error handling** — Always catch exceptions and return error status
5. **Keep it focused** — One tool = one capability

### 3.2 Built-in Tools

ADK provides pre-built tools you can use directly:

```python
from google.adk.tools import google_search, code_execution

agent = Agent(
    name="search_agent",
    model="gemini-2.0-flash",
    instruction="Search the web and execute code as needed.",
    tools=[google_search, code_execution]
)
```

### 3.3 Agent-as-Tool

Use another agent as a tool (the calling agent receives the result):

```python
from google.adk.tools import agent_tool

expert_agent = Agent(
    name="math_expert",
    model="gemini-2.0-flash",
    instruction="You are a math expert. Solve equations precisely."
)

# Wrap agent as a tool
math_tool = agent_tool.AgentTool(agent=expert_agent)

main_agent = Agent(
    name="tutor",
    model="gemini-2.0-flash",
    instruction="You are a tutor. Use the math expert for calculations.",
    tools=[math_tool]
)
```

### 3.4 Third-Party Integrations

ADK integrates with LangChain and CrewAI tools:

```python
# Example: LangChain tool integration (conceptual)
from google.adk.tools import langchain_tool

# Wrap a LangChain tool for use in ADK
adk_tool = langchain_tool.LangChainTool(langchain_tool_instance)
```

---

## PHASE 4: Session, State & Memory

### 4.1 Session State

Agents can read and write to shared session state to pass data between agents:

```python
# Writing to state via output_key
agent = Agent(
    name="data_fetcher",
    model="gemini-2.0-flash",
    instruction="Fetch data and return it.",
    output_key="fetched_data"  # Output stored in state['fetched_data']
)

# Reading from state via instruction template
processor = Agent(
    name="processor",
    model="gemini-2.0-flash",
    instruction="Process this data: {fetched_data}"
    # {fetched_data} is automatically replaced with state['fetched_data']
)
```

### 4.2 State in Custom Agents

```python
class MyCustomAgent(BaseAgent):
    async def _run_async_impl(self, ctx: InvocationContext):
        # Read state
        previous_data = ctx.session.state.get("some_key", "default")

        # Write state
        ctx.session.state["new_key"] = "new_value"

        # State is shared across all agents in the session
        yield types.Content(role="model", parts=[types.Part(text="Done")])
```

---

## PHASE 5: Model Configuration

### 5.1 Model Selection

```python
# Google AI Studio (free tier, simpler setup)
agent = Agent(name="agent", model="gemini-2.0-flash", ...)

# Specific model versions
agent = Agent(name="agent", model="gemini-2.5-pro-preview-06-05", ...)

# Vertex AI models
# Requires GOOGLE_GENAI_USE_VERTEXAI=TRUE in .env
agent = Agent(name="agent", model="gemini-2.0-flash", ...)
```

### 5.2 Using Non-Google Models (via LiteLLM)

ADK supports third-party models through LiteLLM integration:

```python
# Anthropic Claude
agent = Agent(name="agent", model="litellm/anthropic/claude-sonnet-4-20250514", ...)

# Meta Llama
agent = Agent(name="agent", model="litellm/meta/llama-3.1-405b", ...)
```

---

## PHASE 6: Evaluation & Testing

### 6.1 Agent Evaluation

ADK provides a built-in evaluation framework:

```python
# test_cases.json
[
    {
        "input": "What's the weather in Tokyo?",
        "expected_output": "weather report for Tokyo",
        "expected_tools": ["get_weather"],
        "tags": ["weather", "basic"]
    }
]
```

### 6.2 Running Tests

```bash
# Run evaluations
adk eval my_agent/ test_cases.json

# Run with specific tags
adk eval my_agent/ test_cases.json --tags weather
```

---

## PHASE 7: Deployment

### 7.1 Local Development

```bash
# Web UI (development only)
adk web

# CLI mode
adk run my_agent/
```

### 7.2 Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["adk", "api_server", "--agent_dir", "/app", "--port", "8080"]
```

### 7.3 Google Cloud Run

```bash
# Build and deploy
gcloud run deploy my-agent \
    --source . \
    --region us-central1 \
    --allow-unauthenticated
```

### 7.4 Vertex AI Agent Engine

```python
from google.adk.deploy import vertex_ai

# Deploy to Vertex AI
vertex_ai.deploy(
    agent_dir="./my_agent",
    project_id="your-project",
    location="us-central1"
)
```

---

## Common Patterns & Recipes

### Pattern 1: Chatbot with Memory

```python
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService

agent = Agent(
    name="chatbot",
    model="gemini-2.0-flash",
    instruction=(
        "You are a friendly chatbot. Remember the conversation history "
        "and provide contextual responses."
    )
)

# Session service maintains conversation history
session_service = InMemorySessionService()
```

### Pattern 2: RAG Agent (Retrieval-Augmented Generation)

```python
def search_knowledge_base(query: str) -> dict:
    """Search the knowledge base for relevant information.

    Args:
        query: The search query.

    Returns:
        dict: Retrieved documents and relevance scores.
    """
    # Implement your retrieval logic
    return {"status": "success", "documents": [...]}

agent = Agent(
    name="rag_agent",
    model="gemini-2.0-flash",
    instruction=(
        "Answer questions using the knowledge base. Always search first, "
        "then synthesize an answer from the retrieved documents. "
        "Cite your sources."
    ),
    tools=[search_knowledge_base]
)
```

### Pattern 3: Code Review Agent Pipeline

```python
from google.adk.agents import SequentialAgent, LlmAgent

analyzer = LlmAgent(
    name="code_analyzer",
    model="gemini-2.0-flash",
    instruction="Analyze the code for bugs, style issues, and potential improvements.",
    output_key="analysis"
)

security_checker = LlmAgent(
    name="security_checker",
    model="gemini-2.0-flash",
    instruction="Check the code analysis for security vulnerabilities: {analysis}",
    output_key="security_report"
)

reporter = LlmAgent(
    name="review_reporter",
    model="gemini-2.0-flash",
    instruction=(
        "Generate a comprehensive code review report combining:\n"
        "- Code analysis: {analysis}\n"
        "- Security report: {security_report}"
    )
)

root_agent = SequentialAgent(
    name="code_review_pipeline",
    sub_agents=[analyzer, security_checker, reporter]
)
```

### Pattern 4: Error-Resilient Agent with Retry

```python
from google.adk.agents import LoopAgent, SequentialAgent, LlmAgent

executor = LlmAgent(
    name="task_executor",
    model="gemini-2.0-flash",
    instruction="Execute the task. If it fails, explain why.",
    output_key="execution_result"
)

validator = LlmAgent(
    name="result_validator",
    model="gemini-2.0-flash",
    instruction=(
        "Validate the execution result: {execution_result}. "
        "If the result is satisfactory, respond with 'COMPLETED'. "
        "Otherwise, provide feedback for improvement."
    ),
    output_key="validation"
)

retry_loop = LoopAgent(
    name="retry_agent",
    sub_agents=[
        SequentialAgent(name="attempt", sub_agents=[executor, validator])
    ],
    max_iterations=3
)
```

---

## Troubleshooting & Common Issues

### Agent Not Found in `adk web` Dropdown

**Cause**: Running `adk web` from inside the agent folder.
**Fix**: Navigate to the **parent directory** of your agent folder.

```bash
# Wrong
cd my_agent/
adk web

# Correct
cd parent_folder/  # Contains my_agent/ subdirectory
adk web
```

### Windows `_make_subprocess_transport` Error

```bash
adk web --no-reload
```

### Tool Not Being Called

1. **Check docstrings** — The LLM uses docstrings to decide tool usage
2. **Check instruction** — Be explicit about when to use tools
3. **Check return types** — Tools must return serializable types (dict, str, list)

### Model Authentication Issues

```bash
# Google AI Studio: Set API key
export GOOGLE_API_KEY=your-key

# Vertex AI: Authenticate
gcloud auth application-default login
```

### State Not Shared Between Agents

- Ensure you use `output_key` on producing agents
- Use `{key_name}` template syntax in consuming agent's `instruction`
- Both agents must be in the same session

---

## References

- **Official Docs**: https://google.github.io/adk-docs/
- **Quickstart**: https://google.github.io/adk-docs/get-started/quickstart/
- **Agent Types**: https://google.github.io/adk-docs/agents/
- **Multi-Agent**: https://google.github.io/adk-docs/agents/multi-agents/
- **Tools & Integrations**: https://google.github.io/adk-docs/integrations/
- **Deployment**: https://google.github.io/adk-docs/deploy/
- **Evaluation**: https://google.github.io/adk-docs/evaluate/
- **Safety**: https://google.github.io/adk-docs/safety/
- **GitHub**: https://github.com/google/adk-python

---

## Scaffolding Script

When a user asks to create a new ADK agent, use the scaffolding script at `scripts/scaffold_agent.py` to generate the project structure automatically. Run it with:

```bash
python /path/to/this/skill/scripts/scaffold_agent.py \
    --name my_agent \
    --language python \
    --type single \
    --model gemini-2.0-flash \
    --output-dir ./
```

For multi-agent systems:

```bash
python /path/to/this/skill/scripts/scaffold_agent.py \
    --name research_pipeline \
    --language python \
    --type multi \
    --agents "fetcher,analyzer,reporter" \
    --model gemini-2.0-flash \
    --output-dir ./
```

## Validation Script

After creating an agent project, validate its structure:

```bash
python /path/to/this/skill/scripts/validate_agent.py ./my_agent/
```
