#!/usr/bin/env python3
"""
Google ADK Agent Scaffolding Tool

Generates a complete ADK agent project structure with best-practice
boilerplate for single agents, multi-agent pipelines, or tool-rich agents.

Usage:
    python scaffold_agent.py --name my_agent --language python --type single
    python scaffold_agent.py --name pipeline --language python --type multi --agents "fetch,process,report"
    python scaffold_agent.py --name toolbox --language python --type tool-rich --tools "search_db,send_email,read_file"
"""

import argparse
import os
import sys
import textwrap
from pathlib import Path
from datetime import datetime


def create_file(path: Path, content: str):
    """Create a file with content, creating parent dirs as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"  ✅ Created: {path}")


def generate_single_agent(args):
    """Generate a single LlmAgent project."""
    agent_dir = Path(args.output_dir) / args.name
    model = args.model or "gemini-2.0-flash"

    # __init__.py
    create_file(agent_dir / "__init__.py", "from . import agent\n")

    # agent.py
    agent_py = textwrap.dedent(f'''\
        """
        {args.name} - Google ADK Agent
        Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        """
        from google.adk.agents import Agent


        def example_tool(query: str) -> dict:
            """Process a query and return structured results.

            Use this tool when the user asks you to process or analyze something.

            Args:
                query (str): The input query to process.

            Returns:
                dict: Contains 'status' and 'result' keys.
            """
            try:
                # TODO: Implement your tool logic here
                result = f"Processed: {{query}}"
                return {{"status": "success", "result": result}}
            except Exception as e:
                return {{"status": "error", "error_message": str(e)}}


        root_agent = Agent(
            name="{args.name}",
            model="{model}",
            description=(
                "A helpful AI agent powered by Google ADK."
            ),
            instruction=(
                "You are a helpful AI agent. Use the available tools to assist "
                "the user with their requests. Always provide clear, accurate, "
                "and well-structured responses."
            ),
            tools=[example_tool],
        )
    ''')
    create_file(agent_dir / "agent.py", agent_py)

    # .env
    env_content = textwrap.dedent('''\
        # Google ADK Configuration
        # Option 1: Google AI Studio (free tier)
        GOOGLE_GENAI_USE_VERTEXAI=FALSE
        GOOGLE_API_KEY=your-api-key-here

        # Option 2: Google Cloud Vertex AI (production)
        # GOOGLE_GENAI_USE_VERTEXAI=TRUE
        # GOOGLE_CLOUD_PROJECT=your-project-id
        # GOOGLE_CLOUD_LOCATION=us-central1
    ''')
    create_file(Path(args.output_dir) / ".env", env_content)

    # requirements.txt
    create_file(
        Path(args.output_dir) / "requirements.txt",
        "google-adk>=0.5.0\n"
    )

    # tests/test_agent.py
    test_content = textwrap.dedent(f'''\
        """Tests for {args.name} agent."""
        import pytest
        from {args.name}.agent import root_agent, example_tool


        def test_agent_exists():
            """Verify agent is properly configured."""
            assert root_agent is not None
            assert root_agent.name == "{args.name}"


        def test_example_tool_success():
            """Test example tool returns success."""
            result = example_tool("test query")
            assert result["status"] == "success"
            assert "Processed" in result["result"]


        def test_example_tool_has_docstring():
            """Verify tool has a docstring (required for LLM tool use)."""
            assert example_tool.__doc__ is not None
            assert len(example_tool.__doc__) > 10
    ''')
    create_file(Path(args.output_dir) / "tests" / "test_agent.py", test_content)

    return agent_dir


def generate_multi_agent(args):
    """Generate a multi-agent pipeline project."""
    agent_dir = Path(args.output_dir) / args.name
    model = args.model or "gemini-2.0-flash"

    agent_names = [a.strip() for a in (args.agents or "fetch,process,report").split(",")]

    # __init__.py
    create_file(agent_dir / "__init__.py", "from . import agent\n")

    # Build sub-agent definitions
    sub_agent_defs = []
    sub_agent_refs = []

    for i, agent_name in enumerate(agent_names):
        is_last = i == len(agent_names) - 1
        output_key_line = "" if is_last else f'\n    output_key="{agent_name}_output",'

        # Build instruction referencing previous outputs
        if i == 0:
            instruction = f"You are the {agent_name} agent. Perform your specialized task."
        else:
            prev_keys = [f"{{{a.strip()}_output}}" for a in agent_names[:i]]
            instruction = (
                f"You are the {agent_name} agent. "
                f"Use the data from previous steps: {', '.join(prev_keys)}"
            )

        sub_agent_defs.append(textwrap.dedent(f'''\
            {agent_name}_agent = LlmAgent(
                name="{agent_name}",
                model="{model}",
                instruction=(
                    "{instruction}"
                ),{output_key_line}
            )
        '''))
        sub_agent_refs.append(f"    {agent_name}_agent,")

    agent_py = textwrap.dedent(f'''\
        """
        {args.name} - Multi-Agent Pipeline (Google ADK)
        Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        Pipeline stages: {' → '.join(agent_names)}
        """
        from google.adk.agents import SequentialAgent, LlmAgent


    ''')

    agent_py += "\n".join(sub_agent_defs)
    agent_py += "\n"
    agent_py += textwrap.dedent(f'''\
        # Sequential pipeline orchestrator
        root_agent = SequentialAgent(
            name="{args.name}",
            sub_agents=[
    ''')
    agent_py += "\n".join(sub_agent_refs)
    agent_py += "\n    ]\n)\n"

    create_file(agent_dir / "agent.py", agent_py)

    # .env
    env_content = textwrap.dedent('''\
        # Google ADK Configuration
        GOOGLE_GENAI_USE_VERTEXAI=FALSE
        GOOGLE_API_KEY=your-api-key-here
    ''')
    create_file(Path(args.output_dir) / ".env", env_content)

    # requirements.txt
    create_file(
        Path(args.output_dir) / "requirements.txt",
        "google-adk>=0.5.0\n"
    )

    return agent_dir


def generate_tool_rich_agent(args):
    """Generate an agent with multiple custom tools."""
    agent_dir = Path(args.output_dir) / args.name
    model = args.model or "gemini-2.0-flash"

    tool_names = [t.strip() for t in (args.tools or "search,analyze,summarize").split(",")]

    # __init__.py
    create_file(agent_dir / "__init__.py", "from . import agent\n")

    # Generate tool functions
    tool_defs = []
    for tool_name in tool_names:
        tool_defs.append(textwrap.dedent(f'''\
            def {tool_name}(query: str) -> dict:
                """{tool_name.replace("_", " ").title()} - processes the given query.

                Use this tool when the user needs to {tool_name.replace("_", " ")} something.

                Args:
                    query (str): The input for this tool.

                Returns:
                    dict: Contains 'status' and 'result' keys.
                """
                try:
                    # TODO: Implement {tool_name} logic
                    result = f"[{tool_name}] Processed: {{query}}"
                    return {{"status": "success", "result": result}}
                except Exception as e:
                    return {{"status": "error", "error_message": str(e)}}

        '''))

    tools_list = ", ".join(tool_names)
    tools_desc = ", ".join([t.replace("_", " ") for t in tool_names])

    agent_py = textwrap.dedent(f'''\
        """
        {args.name} - Tool-Rich Agent (Google ADK)
        Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        Available tools: {tools_desc}
        """
        from google.adk.agents import Agent


    ''')
    agent_py += "\n".join(tool_defs)
    agent_py += textwrap.dedent(f'''\
        root_agent = Agent(
            name="{args.name}",
            model="{model}",
            description=(
                "An AI agent with specialized tools: {tools_desc}."
            ),
            instruction=(
                "You are a capable AI agent with access to the following tools: "
                "{tools_desc}. "
                "Use the appropriate tool based on the user's request. "
                "Always explain what you're doing and present results clearly."
            ),
            tools=[{tools_list}],
        )
    ''')

    create_file(agent_dir / "agent.py", agent_py)

    # .env & requirements.txt
    create_file(
        Path(args.output_dir) / ".env",
        "GOOGLE_GENAI_USE_VERTEXAI=FALSE\nGOOGLE_API_KEY=your-api-key-here\n"
    )
    create_file(
        Path(args.output_dir) / "requirements.txt",
        "google-adk>=0.5.0\n"
    )

    return agent_dir


def main():
    parser = argparse.ArgumentParser(
        description="Google ADK Agent Scaffolding Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent('''\
            Examples:
              %(prog)s --name my_agent --type single
              %(prog)s --name pipeline --type multi --agents "fetch,process,report"
              %(prog)s --name toolbox --type tool-rich --tools "search,analyze,summarize"
        ''')
    )

    parser.add_argument("--name", required=True, help="Agent name (snake_case)")
    parser.add_argument("--language", default="python", choices=["python", "typescript"],
                        help="Programming language (default: python)")
    parser.add_argument("--type", default="single", choices=["single", "multi", "tool-rich"],
                        help="Agent type (default: single)")
    parser.add_argument("--model", default="gemini-2.0-flash",
                        help="LLM model (default: gemini-2.0-flash)")
    parser.add_argument("--agents", default=None,
                        help="Comma-separated sub-agent names (for multi type)")
    parser.add_argument("--tools", default=None,
                        help="Comma-separated tool names (for tool-rich type)")
    parser.add_argument("--output-dir", default=".",
                        help="Output directory (default: current directory)")

    args = parser.parse_args()

    print(f"\n🚀 Google ADK Agent Scaffolding")
    print(f"   Type: {args.type}")
    print(f"   Name: {args.name}")
    print(f"   Language: {args.language}")
    print(f"   Model: {args.model}")
    print(f"   Output: {args.output_dir}")
    print()

    if args.language == "typescript":
        print("⚠️  TypeScript scaffolding is experimental. Consider using Python for full ADK support.")
        print()

    generators = {
        "single": generate_single_agent,
        "multi": generate_multi_agent,
        "tool-rich": generate_tool_rich_agent,
    }

    agent_dir = generators[args.type](args)

    print(f"\n✅ Agent project created at: {agent_dir}")
    print(f"\n📋 Next steps:")
    print(f"   1. cd {Path(args.output_dir).resolve()}")
    print(f"   2. pip install -r requirements.txt")
    print(f"   3. Edit .env with your API key")
    print(f"   4. adk web")
    print(f"   5. Open http://localhost:8000")
    print()


if __name__ == "__main__":
    main()
