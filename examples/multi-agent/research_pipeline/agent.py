"""
Research Pipeline — Multi-Agent Example
Demonstrates SequentialAgent + ParallelAgent composition.

Pipeline: [Parallel Gathering] → [Analysis] → [Report Generation]
"""
from google.adk.agents import SequentialAgent, ParallelAgent, LlmAgent


# --- Phase 1: Parallel Data Gathering ---

web_researcher = LlmAgent(
    name="web_researcher",
    model="gemini-2.0-flash",
    instruction=(
        "You are a web research specialist. Search for the latest "
        "information about the user's topic from web sources. "
        "Focus on recent news and developments."
    ),
    output_key="web_findings"
)

academic_researcher = LlmAgent(
    name="academic_researcher",
    model="gemini-2.0-flash",
    instruction=(
        "You are an academic research specialist. Find scholarly "
        "perspectives, research papers, and expert opinions on "
        "the user's topic."
    ),
    output_key="academic_findings"
)

industry_researcher = LlmAgent(
    name="industry_researcher",
    model="gemini-2.0-flash",
    instruction=(
        "You are an industry analyst. Find business insights, "
        "market trends, and industry-specific information about "
        "the user's topic."
    ),
    output_key="industry_findings"
)

gather_phase = ParallelAgent(
    name="gather_phase",
    sub_agents=[web_researcher, academic_researcher, industry_researcher]
)


# --- Phase 2: Analysis ---

analyzer = LlmAgent(
    name="analyzer",
    model="gemini-2.0-flash",
    instruction=(
        "You are a research analyst. Synthesize findings from "
        "multiple sources into a coherent analysis.\n\n"
        "Web findings: {web_findings}\n"
        "Academic findings: {academic_findings}\n"
        "Industry findings: {industry_findings}\n\n"
        "Identify:\n"
        "1. Key themes and consensus\n"
        "2. Contradictions or debates\n"
        "3. Knowledge gaps\n"
        "4. Actionable insights"
    ),
    output_key="analysis"
)


# --- Phase 3: Report Generation ---

reporter = LlmAgent(
    name="reporter",
    model="gemini-2.0-flash",
    instruction=(
        "You are a report writer. Create a well-structured research "
        "report based on the following analysis:\n\n"
        "{analysis}\n\n"
        "Format the report with:\n"
        "- Executive Summary\n"
        "- Key Findings\n"
        "- Detailed Analysis\n"
        "- Recommendations\n"
        "- Sources and References"
    )
)


# --- Pipeline Composition ---

root_agent = SequentialAgent(
    name="research_pipeline",
    sub_agents=[gather_phase, analyzer, reporter]
)
