# Google ADK Architecture Reference

## Agent Type Decision Tree

```
Start
  │
  ├─ Need LLM reasoning?
  │     ├─ YES → LlmAgent (Agent)
  │     │    ├─ Single task? → Simple Agent with tools
  │     │    └─ Needs delegation? → Agent with sub_agents
  │     │
  │     └─ NO → Workflow Agent or Custom Agent
  │          ├─ Fixed sequential steps? → SequentialAgent
  │          ├─ Independent parallel tasks? → ParallelAgent
  │          ├─ Iterative refinement? → LoopAgent
  │          └─ Custom logic? → BaseAgent (extend)
  │
  └─ Multi-Agent System?
       ├─ LLM decides routing → Parent Agent + sub_agents
       ├─ Fixed pipeline → SequentialAgent orchestrator
       ├─ Mixed → Workflow agents with LLM agent children
       └─ Complex → Nested hierarchy (workflow + LLM agents)
```

## Core Classes

### `Agent` / `LlmAgent`

The primary agent type. Uses an LLM for reasoning, planning, and tool selection.

| Parameter       | Type           | Required | Description                                 |
|----------------|----------------|----------|---------------------------------------------|
| `name`         | `str`          | ✅       | Unique identifier                           |
| `model`        | `str`          | ✅       | LLM model identifier                       |
| `instruction`  | `str`          | ✅       | System prompt for agent behavior            |
| `description`  | `str`          | 📝       | Used for delegation decisions               |
| `tools`        | `List`         | ❌       | Callable functions available to the agent   |
| `sub_agents`   | `List[Agent]`  | ❌       | Child agents for delegation                 |
| `output_key`   | `str`          | ❌       | Key to store output in session state        |

### `SequentialAgent`

Executes sub-agents one after another. No LLM involved in orchestration.

```python
pipeline = SequentialAgent(
    name="pipeline",
    sub_agents=[step1, step2, step3]  # Runs in order
)
```

### `ParallelAgent`

Executes sub-agents concurrently. Results available via `output_key`.

```python
parallel = ParallelAgent(
    name="gather",
    sub_agents=[search1, search2, search3]  # Runs simultaneously
)
```

### `LoopAgent`

Repeats sub-agents until completion or max iterations.

```python
loop = LoopAgent(
    name="refine",
    sub_agents=[attempt_agent],
    max_iterations=5
)
```

### `BaseAgent`

Base class for custom non-LLM agents. Override `_run_async_impl`.

```python
class MyAgent(BaseAgent):
    async def _run_async_impl(self, ctx: InvocationContext):
        # Custom logic
        ctx.session.state["key"] = "value"
        yield types.Content(role="model", parts=[types.Part(text="Done")])
```

## Data Flow

### Session State

```
Agent A (output_key="data_a")
    │
    ▼ writes to state["data_a"]
    │
Agent B (instruction="Process {data_a}")
    │
    ▼ reads from state["data_a"]
    │
Agent C (instruction="Summarize {data_a}")
```

### Execution Flow Patterns

**Sequential**: `A → B → C` (each waits for preceding)

**Parallel**: `A ∥ B ∥ C` (all run concurrently)

**Loop**: `A → check → A → check → ... → done`

**Delegation**: `Parent → decides → Child_X`

**Nested**: `Sequential[Parallel[A, B], C, Loop[D]]`

## Model Compatibility

| Provider   | Model Format                              | Auth Required             |
|-----------|-------------------------------------------|---------------------------|
| Gemini    | `gemini-2.0-flash`                        | `GOOGLE_API_KEY`          |
| Vertex AI | `gemini-2.0-flash`                        | `gcloud auth` + env vars  |
| Anthropic | `litellm/anthropic/claude-sonnet-4-20250514`   | LiteLLM config            |
| Meta      | `litellm/meta/llama-3.1-405b`            | LiteLLM config            |
| Mistral   | `litellm/mistral/mistral-large-latest`   | LiteLLM config            |

## Deployment Options

| Target              | Command / Method                                         |
|--------------------|---------------------------------------------------------|
| Local Dev (Web UI) | `adk web`                                               |
| Local Dev (CLI)    | `adk run agent_name/`                                   |
| Docker             | `adk api_server --agent_dir /app --port 8080`           |
| Cloud Run          | `gcloud run deploy --source .`                          |
| Vertex AI          | `vertex_ai.deploy(agent_dir=..., project_id=...)`      |
| Kubernetes         | Custom Dockerfile + k8s manifests                        |
