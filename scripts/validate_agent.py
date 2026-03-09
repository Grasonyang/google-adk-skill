#!/usr/bin/env python3
"""
Google ADK Agent Project Validator

Validates that an ADK agent project has the correct structure,
required files, and follows best practices.

Usage:
    python validate_agent.py ./my_agent/
    python validate_agent.py ./my_agent/ --strict
"""

import argparse
import ast
import os
import sys
import textwrap
from pathlib import Path


class ValidationResult:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    def ok(self, msg):
        self.info.append(msg)

    @property
    def passed(self):
        return len(self.errors) == 0

    def report(self):
        print("\n" + "=" * 60)
        print("  Google ADK Agent Validation Report")
        print("=" * 60)

        if self.info:
            print("\n✅ Passed:")
            for msg in self.info:
                print(f"   • {msg}")

        if self.warnings:
            print("\n⚠️  Warnings:")
            for msg in self.warnings:
                print(f"   • {msg}")

        if self.errors:
            print("\n❌ Errors:")
            for msg in self.errors:
                print(f"   • {msg}")

        print("\n" + "-" * 60)
        if self.passed:
            print("  🎉 Validation PASSED")
        else:
            print(f"  ❌ Validation FAILED ({len(self.errors)} error(s))")
        print("-" * 60 + "\n")

        return self.passed


def validate_structure(agent_dir: Path, result: ValidationResult):
    """Validate basic project structure."""
    if not agent_dir.is_dir():
        result.error(f"Agent directory not found: {agent_dir}")
        return

    result.ok(f"Agent directory exists: {agent_dir.name}/")

    # Check __init__.py
    init_file = agent_dir / "__init__.py"
    if init_file.exists():
        content = init_file.read_text()
        if "from . import agent" in content or "from .agent import" in content:
            result.ok("__init__.py imports agent module")
        else:
            result.error(
                "__init__.py must import agent module. "
                'Add: from . import agent'
            )
    else:
        result.error("Missing __init__.py — required for ADK to discover the agent")

    # Check agent.py
    agent_file = agent_dir / "agent.py"
    if agent_file.exists():
        result.ok("agent.py exists")
    else:
        result.error("Missing agent.py — this is the main agent definition file")
        return

    # Check .env in parent
    env_file = agent_dir.parent / ".env"
    if env_file.exists():
        result.ok(".env file found in parent directory")
        env_content = env_file.read_text()
        if "GOOGLE_API_KEY" in env_content or "GOOGLE_GENAI_USE_VERTEXAI" in env_content:
            result.ok(".env contains Google API configuration")
        else:
            result.warn(".env may be missing Google API configuration")
    else:
        result.warn(
            "No .env file in parent directory. "
            "You'll need API credentials to run the agent."
        )


def validate_agent_py(agent_dir: Path, result: ValidationResult, strict: bool = False):
    """Validate agent.py contents."""
    agent_file = agent_dir / "agent.py"
    if not agent_file.exists():
        return

    content = agent_file.read_text()

    # Check for root_agent
    if "root_agent" in content:
        result.ok("root_agent is defined")
    else:
        result.error(
            "No 'root_agent' found in agent.py. "
            "ADK requires a 'root_agent' variable to identify the entry point."
        )

    # Check for Agent import
    if "from google.adk" in content:
        result.ok("Google ADK imports found")
    else:
        result.error("No Google ADK imports found (from google.adk...)")

    # Parse AST for deeper analysis
    try:
        tree = ast.parse(content)
    except SyntaxError as e:
        result.error(f"Syntax error in agent.py: {e}")
        return

    # Check tool functions have docstrings
    functions = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
    ]

    for func in functions:
        docstring = ast.get_docstring(func)
        if docstring:
            if len(docstring) < 10:
                result.warn(
                    f"Function '{func.name}' has a very short docstring. "
                    "LLMs use docstrings to decide when to call tools."
                )
            else:
                result.ok(f"Function '{func.name}' has adequate docstring")
        else:
            if strict:
                result.error(
                    f"Function '{func.name}' is missing a docstring. "
                    "Docstrings are critical for LLM tool selection."
                )
            else:
                result.warn(
                    f"Function '{func.name}' has no docstring. "
                    "Consider adding one for better LLM tool usage."
                )

        # Check return type annotation
        if func.returns is None and strict:
            result.warn(
                f"Function '{func.name}' has no return type annotation. "
                "Consider adding -> dict for tool functions."
            )

    # Check for model specification
    if "model=" in content:
        result.ok("Model is specified in agent definition")
    else:
        result.warn("No model specified. Ensure your Agent has a 'model' parameter.")


def validate_requirements(agent_dir: Path, result: ValidationResult):
    """Check requirements.txt."""
    req_file = agent_dir.parent / "requirements.txt"
    if req_file.exists():
        content = req_file.read_text()
        if "google-adk" in content:
            result.ok("requirements.txt includes google-adk")
        else:
            result.warn("requirements.txt doesn't include google-adk")
    else:
        result.warn("No requirements.txt found in parent directory")


def validate_tests(agent_dir: Path, result: ValidationResult):
    """Check for test files."""
    test_dir = agent_dir.parent / "tests"
    if test_dir.is_dir():
        test_files = list(test_dir.glob("test_*.py"))
        if test_files:
            result.ok(f"Found {len(test_files)} test file(s)")
        else:
            result.warn("tests/ directory exists but no test files found")
    else:
        result.warn("No tests/ directory found. Consider adding tests.")


def main():
    parser = argparse.ArgumentParser(
        description="Validate Google ADK Agent Project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("agent_dir", help="Path to agent directory")
    parser.add_argument("--strict", action="store_true",
                        help="Enable strict validation mode")

    args = parser.parse_args()
    agent_dir = Path(args.agent_dir).resolve()

    result = ValidationResult()

    print(f"\n🔍 Validating ADK agent: {agent_dir}")

    validate_structure(agent_dir, result)
    validate_agent_py(agent_dir, result, strict=args.strict)
    validate_requirements(agent_dir, result)
    validate_tests(agent_dir, result)

    passed = result.report()
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
