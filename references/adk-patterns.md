# Google ADK Common Patterns & Best Practices

## Pattern Catalog

### 1. Simple Q&A Agent

The most basic ADK agent — answers questions using tools.

```python
from google.adk.agents import Agent

def lookup(topic: str) -> dict:
    """Look up information about a topic.

    Args:
        topic: The topic to look up.

    Returns:
        dict: Contains status and relevant information.
    """
    # Your lookup logic here
    return {"status": "success", "info": f"Information about {topic}"}

root_agent = Agent(
    name="qa_agent",
    model="gemini-2.0-flash",
    description="Answers questions by looking up information.",
    instruction=(
        "You answer user questions. Use the lookup tool to find information "
        "before answering. Always cite your source."
    ),
    tools=[lookup],
)
```

**When to use**: Simple single-purpose agents, chatbots, FAQ systems.

---

### 2. Pipeline Agent (ETL / Data Processing)

Sequential processing with data flowing through stages.

```python
from google.adk.agents import SequentialAgent, LlmAgent

extract = LlmAgent(
    name="extractor",
    model="gemini-2.0-flash",
    instruction="Extract structured data from the user's input. Output as JSON.",
    output_key="extracted_data"
)

transform = LlmAgent(
    name="transformer",
    model="gemini-2.0-flash",
    instruction=(
        "Transform the extracted data: {extracted_data}. "
        "Clean it, normalize values, and add computed fields."
    ),
    output_key="transformed_data"
)

load = LlmAgent(
    name="loader",
    model="gemini-2.0-flash",
    instruction=(
        "Generate a summary report from the transformed data: {transformed_data}. "
        "Present it in a clear, readable format."
    )
)

root_agent = SequentialAgent(
    name="etl_pipeline",
    sub_agents=[extract, transform, load]
)
```

**When to use**: Data pipelines, document processing, content generation workflows.

---

### 3. Research Agent (Parallel Gathering + Analysis)

Gather information from multiple sources simultaneously, then analyze.

```python
from google.adk.agents import SequentialAgent, ParallelAgent, LlmAgent

# Phase 1: Parallel data gathering
source_a = LlmAgent(
    name="source_a_fetcher",
    model="gemini-2.0-flash",
    instruction="Search for technical documentation on the topic.",
    output_key="tech_docs",
    tools=[search_tech_docs]
)

source_b = LlmAgent(
    name="source_b_fetcher",
    model="gemini-2.0-flash",
    instruction="Search for academic papers on the topic.",
    output_key="papers",
    tools=[search_papers]
)

source_c = LlmAgent(
    name="source_c_fetcher",
    model="gemini-2.0-flash",
    instruction="Search for community discussions on the topic.",
    output_key="discussions",
    tools=[search_forums]
)

gather = ParallelAgent(
    name="gather_phase",
    sub_agents=[source_a, source_b, source_c]
)

# Phase 2: Analysis
analyze = LlmAgent(
    name="analyzer",
    model="gemini-2.0-flash",
    instruction=(
        "Synthesize a comprehensive analysis from:\n"
        "- Technical docs: {tech_docs}\n"
        "- Academic papers: {papers}\n"
        "- Community discussions: {discussions}\n\n"
        "Identify key findings, consensus, and disagreements."
    )
)

root_agent = SequentialAgent(
    name="research_agent",
    sub_agents=[gather, analyze]
)
```

**When to use**: Research tasks, competitive analysis, comprehensive reports.

---

### 4. Supervisor / Delegation Agent

Parent agent that dynamically routes to specialist children.

```python
from google.adk.agents import Agent

# Specialist agents
code_agent = Agent(
    name="code_expert",
    model="gemini-2.0-flash",
    description=(
        "Expert in writing, reviewing, and debugging code. "
        "Use for any programming-related questions."
    ),
    instruction="You are a coding expert. Write clean, well-documented code.",
    tools=[run_code, lint_code]
)

data_agent = Agent(
    name="data_expert",
    model="gemini-2.0-flash",
    description=(
        "Expert in data analysis, statistics, and visualization. "
        "Use for any data-related questions."
    ),
    instruction="You are a data analysis expert. Provide insights with charts.",
    tools=[query_database, create_chart]
)

writing_agent = Agent(
    name="writing_expert",
    model="gemini-2.0-flash",
    description=(
        "Expert in writing, editing, and content creation. "
        "Use for emails, documents, blog posts."
    ),
    instruction="You are a writing expert. Create polished, engaging content."
)

# Supervisor / Router
root_agent = Agent(
    name="supervisor",
    model="gemini-2.0-flash",
    description="Routes requests to the appropriate specialist.",
    instruction=(
        "You are a supervisor agent. Analyze the user's request and "
        "delegate to the most appropriate specialist:\n"
        "- code_expert: for programming tasks\n"
        "- data_expert: for data analysis\n"
        "- writing_expert: for content creation\n\n"
        "If a request spans multiple areas, handle them sequentially."
    ),
    sub_agents=[code_agent, data_agent, writing_agent]
)
```

**When to use**: General-purpose assistants, customer service, complex task routing.

---

### 5. Validation Loop Agent

Iteratively improve output until quality threshold is met.

```python
from google.adk.agents import SequentialAgent, LoopAgent, LlmAgent

generator = LlmAgent(
    name="generator",
    model="gemini-2.0-flash",
    instruction=(
        "Generate or improve content based on the request. "
        "If there's feedback in {feedback}, incorporate it. "
        "Produce the best possible output."
    ),
    output_key="draft"
)

reviewer = LlmAgent(
    name="reviewer",
    model="gemini-2.0-flash",
    instruction=(
        "Review the draft: {draft}\n\n"
        "Evaluate quality on these criteria:\n"
        "1. Accuracy\n"
        "2. Completeness\n"
        "3. Clarity\n\n"
        "If ALL criteria score 8/10 or above, respond EXACTLY with: APPROVED\n"
        "Otherwise, provide specific feedback for improvement."
    ),
    output_key="feedback"
)

root_agent = LoopAgent(
    name="quality_loop",
    sub_agents=[
        SequentialAgent(
            name="generate_and_review",
            sub_agents=[generator, reviewer]
        )
    ],
    max_iterations=3
)
```

**When to use**: Content generation, code generation, any task needing iterative refinement.

---

## Best Practices

### Tool Design

1. **Descriptive docstrings** — LLMs read docstrings to understand tools
2. **Clear parameter names** — Use descriptive names, not abbreviations
3. **Type hints** — Always annotate parameters and return types
4. **Consistent return format** — Use `{"status": "success/error", ...}`
5. **Error handling** — Always catch exceptions in tool functions
6. **Single responsibility** — One tool = one clear capability

### Agent Design

1. **Descriptive names** — Use `snake_case` that describes the agent's role
2. **Clear instructions** — Be specific about behavior expectations
3. **Good descriptions** — Critical for delegation decisions
4. **Use output_key** — For agents that produce data for downstream consumers
5. **Template references** — Use `{key}` in instructions to read from state

### Multi-Agent Design

1. **Minimize agent count** — Only add agents when truly needed
2. **Clear responsibilities** — Each agent should have a distinct role
3. **State management** — Plan your data flow with `output_key` and `{templates}`
4. **Test individually** — Test each agent in isolation before composing
5. **Safety limits** — Always set `max_iterations` on LoopAgent

### Security

1. **Never hardcode API keys** — Use `.env` files
2. **Validate tool inputs** — Don't trust LLM-generated tool arguments
3. **Limit tool capabilities** — Don't give agents unnecessary permissions
4. **Review agent outputs** — Especially for agents that perform actions
5. **Rate limiting** — Implement rate limits for production deployments
