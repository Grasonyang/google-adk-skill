# 🤖 Google ADK Skill for Antigravity

An **Antigravity global skill** that teaches your AI assistant how to build, debug, and deploy agents using [Google's Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

## 📋 Overview

This skill provides comprehensive knowledge and tooling for:

- **Scaffolding** new ADK agent projects (single, multi-agent, tool-rich)
- **Architectural guidance** for agent design patterns
- **Code generation** with best practices (docstrings, error handling, state management)
- **Multi-agent orchestration** (Sequential, Parallel, Loop, Delegation)
- **Deployment** strategies (local, Docker, Cloud Run, Vertex AI)
- **Troubleshooting** common ADK issues

## 🚀 Installation

### Symlink to Antigravity Global Skills

To make this skill globally available in all your projects:

```bash
# Create a symlink in the Antigravity global skills directory
ln -s /path/to/google-adk-skill ~/.gemini/antigravity/skills/google-adk-assistant
```

After symlinking, the skill will be automatically activated when you mention ADK-related topics in any project.

### Verify Installation

The skill should appear in the available skills list. Look for:

```
- google-adk-assistant: Skill for building AI agents using Google's Agent Development Kit (ADK)...
```

## 📂 Project Structure

```
google-adk-skill/
├── SKILL.md                              ← Main skill instructions (read by AI)
├── README.md                             ← This file
├── scripts/
│   ├── scaffold_agent.py                 ← Project scaffolding tool
│   └── validate_agent.py                 ← Project validation tool
├── references/
│   ├── adk-architecture.md               ← Architecture reference
│   └── adk-patterns.md                   ← Common patterns & best practices
└── examples/
    ├── single-agent/                     ← Basic single agent example
    │   └── weather_time_agent/
    ├── multi-agent/                      ← Multi-agent pipeline example
    │   └── research_pipeline/
    └── tool-rich-agent/                  ← Agent with custom tools example
        └── devops_assistant/
```

## 🛠 Usage

### Scaffolding a New Agent

```bash
# Single agent
python scripts/scaffold_agent.py --name my_agent --type single

# Multi-agent pipeline
python scripts/scaffold_agent.py --name my_pipeline --type multi --agents "fetch,process,report"

# Tool-rich agent
python scripts/scaffold_agent.py --name my_toolbox --type tool-rich --tools "search,analyze,summarize"
```

### Validating an Agent Project

```bash
python scripts/validate_agent.py ./my_agent/
python scripts/validate_agent.py ./my_agent/ --strict
```

### Natural Language Triggers

The skill activates when you say things like:

- "Create an ADK agent for ..."
- "Build a Google agent that ..."
- "Set up a multi-agent pipeline with ADK"
- "How do I use SequentialAgent?"
- "Deploy my agent to Cloud Run"

## 📚 What Google ADK Is

**Agent Development Kit (ADK)** is Google's open-source framework for building AI agents. Key features:

| Feature              | Description                                                |
|---------------------|------------------------------------------------------------|
| Multi-Agent         | Hierarchical agent composition with workflow orchestration  |
| Model Agnostic      | Works with Gemini, Anthropic, Meta, Mistral via LiteLLM    |
| Rich Tools          | Google Search, Code Exec, RAG, custom functions             |
| Workflow Agents     | SequentialAgent, ParallelAgent, LoopAgent                   |
| Deployment          | Local, Docker, Cloud Run, Vertex AI Agent Engine           |
| Evaluation          | Built-in test framework for agent responses                |

## 📖 References

- [ADK Official Docs](https://google.github.io/adk-docs/)
- [ADK GitHub (Python)](https://github.com/google/adk-python)
- [ADK Quickstart](https://google.github.io/adk-docs/get-started/quickstart/)
- [Multi-Agent Systems](https://google.github.io/adk-docs/agents/multi-agents/)

## 📄 License

This skill is provided as-is for educational and productivity purposes.
