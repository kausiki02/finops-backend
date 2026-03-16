"""
agents/finops_crew.py
---------------------
Assembles the full FinOps multi-agent crew.

This is where:
- All 5 agents are created
- All tasks are defined (what each agent must produce)
- The Crew is assembled and run
- The final report is returned
"""

from crewai import Crew, Task, Process
from agents.finops_agents import (
    create_supervisor_agent,
    create_spike_detector_agent,
    create_waste_detector_agent,
    create_optimization_agent,
    create_reporting_agent
)


def build_finops_crew() -> Crew:
    """Build and return the full FinOps CrewAI crew."""

    # ── Create all agents ──────────────────────────────
    supervisor        = create_supervisor_agent()
    spike_detector    = create_spike_detector_agent()
    waste_detector    = create_waste_detector_agent()
    optimizer         = create_optimization_agent()
    reporter          = create_reporting_agent()

    # ── Define tasks (one per agent) ──────────────────
    # Each task has:
    # - description: exactly what to do
    # - expected_output: what a good result looks like
    # - agent: who does it

    task_supervise = Task(
        description=(
            "Load the AWS cost data and produce an overview. "
            "Use the Load AWS Cost Data tool and Get Cost Summary tool. "
            "Identify: total spend, top spending services, top spending teams, "
            "date range covered, and any immediately obvious concerns. "
            "This overview will be used by the rest of the team."
        ),
        expected_output=(
            "A structured cost overview including: total spend, breakdown by service, "
            "breakdown by team, breakdown by environment, and daily cost trend. "
            "Flag any services or teams that stand out as unusually high."
        ),
        agent=supervisor
    )

    task_detect_spikes = Task(
        description=(
            "Using the Detect Cost Spikes tool, find all resources where costs "
            "spiked abnormally. For each spike: identify the resource, date, "
            "service, normal cost vs spike cost, the ratio, and the owning team. "
            "Sort spikes by severity (highest ratio first)."
        ),
        expected_output=(
            "A detailed spike report listing every cost anomaly found. "
            "For each spike: resource_id, service, date, normal_avg_cost, "
            "spike_cost, spike_ratio, team. Include a summary of total "
            "unexpected spend from all spikes combined."
        ),
        agent=spike_detector
    )

    task_detect_waste = Task(
        description=(
            "Using the Detect Idle and Wasteful Resources tool, find all "
            "wasteful resources. Categories to cover: "
            "1) Idle/low-usage EC2 instances "
            "2) Expensive RDS instances in non-production environments "
            "3) GPU instances that may not be fully utilised. "
            "For each waste item: quantify the cost and name the owning team."
        ),
        expected_output=(
            "A waste inventory report with every wasteful resource found. "
            "Group by waste type. For each item: resource_id, waste_type, "
            "cost, team, environment, and reason it's wasteful. "
            "Include total estimated waste in USD."
        ),
        agent=waste_detector
    )

    task_optimize = Task(
        description=(
            "Based on the spike analysis and waste detection findings already produced, "
            "create a prioritized list of optimization recommendations. "
            "You can also use the Get Cost Summary tool for additional context. "
            "For EACH recommendation provide: "
            "1) What action to take "
            "2) Which resource/service it applies to "
            "3) Estimated monthly savings in USD "
            "4) Effort: Low / Medium / High "
            "5) Team responsible "
            "6) Timeline: Immediate / This Sprint / This Quarter"
        ),
        expected_output=(
            "A prioritized recommendations list with at least 6 specific actions. "
            "Sorted by estimated savings (highest first). "
            "Each recommendation must be concrete and actionable, not vague. "
            "End with total potential monthly savings if all recommendations are implemented."
        ),
        agent=optimizer
    )

    task_report = Task(
        description=(
            "Using all findings from the supervisor, spike detector, waste detector, "
            "and optimization strategist, write a complete FinOps report. "
            "Structure it as follows:\n\n"
            "# AWS FinOps Analysis Report\n"
            "## Executive Summary\n"
            "## Cost Overview\n"
            "## Cost Spike Analysis\n"
            "## Waste & Idle Resources\n"
            "## Optimization Recommendations\n"
            "## Action Plan (with owners and timeline)\n"
            "## Conclusion\n\n"
            "Make it professional, clear, and actionable. "
            "Use the Get Cost Summary tool if you need any final numbers."
        ),
        expected_output=(
            "A complete, well-structured FinOps report in Markdown format. "
            "Must include all 7 sections. Must be readable by both engineers "
            "and non-technical finance stakeholders. Must end with a clear "
            "prioritized action plan table."
        ),
        agent=reporter
    )

    # ── Assemble the crew ─────────────────────────────
    crew = Crew(
        agents=[supervisor, spike_detector, waste_detector, optimizer, reporter],
        tasks=[task_supervise, task_detect_spikes, task_detect_waste,
               task_optimize, task_report],
        process=Process.sequential,  # Tasks run in order, each agent sees previous results
        verbose=True,
        max_rpm = 10,
        max_iter=15
    )

    return crew


def run_finops_analysis() -> str:
    import anthropic
    from tools.data_tools import get_cost_summary, detect_cost_spikes, detect_idle_resources
    
    client = anthropic.Anthropic()
    
    summary = get_cost_summary()
    spikes = detect_cost_spikes()
    waste = detect_idle_resources()
    
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": f"""You are a FinOps expert. Write a complete professional FinOps report with these sections:
# AWS FinOps Analysis Report
## Executive Summary
## Cost Overview
## Cost Spike Analysis
## Waste & Idle Resources
## Optimization Recommendations (at least 6 with savings estimates)
## Action Plan

Here is the data:
COST SUMMARY: {summary}
SPIKES: {spikes}
WASTE: {waste}"""
        }]
    )
    return response.content[0].text
