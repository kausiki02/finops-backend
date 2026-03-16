"""
agents/finops_agents.py
-----------------------
Defines all 5 agents in the FinOps multi-agent system.

Each agent has:
- role: their job title
- goal: what they're trying to achieve
- backstory: context that shapes how they think
- tools: Python functions they can call
"""

import os
from crewai import Agent
from langchain.tools import tool
from dotenv import load_dotenv
from tools.data_tools import (
    load_cost_data,
    detect_cost_spikes,
    detect_idle_resources,
    get_cost_summary
)
load_dotenv()
os.environ["OPENAI_API_KEY"] = "NA"


# ─────────────────────────────────────────────
# Wrap tools so CrewAI can use them
# ─────────────────────────────────────────────

@tool("Load AWS Cost Data")
def tool_load_data() -> str:
    """Load all AWS cost data from CSV file."""
    return load_cost_data()

@tool("Detect Cost Spikes")
def tool_detect_spikes() -> str:
    """Detect services/resources where costs spiked abnormally high."""
    return detect_cost_spikes()

@tool("Detect Idle and Wasteful Resources")
def tool_detect_waste() -> str:
    """Find idle EC2s, oversized RDS, forgotten GPU instances and other waste."""
    return detect_idle_resources()

@tool("Get Cost Summary")
def tool_cost_summary() -> str:
    """Get total spend broken down by service, team, environment and date."""
    return get_cost_summary()


# ─────────────────────────────────────────────
# Agent 1: Supervisor
# ─────────────────────────────────────────────

def create_supervisor_agent() -> Agent:
    """
    The Supervisor orchestrates the analysis.
    It reads the full cost data and directs the overall investigation.
    """
    return Agent(
        role="FinOps Supervisor",
        goal=(
            "Oversee the complete AWS cost analysis. "
            "Load the cost data, understand the overall spending picture, "
            "and ensure the team produces a thorough FinOps report."
        ),
        backstory=(
            "You are a senior FinOps engineer with 10 years of experience "
            "managing cloud costs for fast-growing startups. You know that "
            "small inefficiencies compound quickly and you're obsessed with "
            "making sure every dollar of cloud spend is justified."
        ),
        tools=[tool_load_data, tool_cost_summary],
        verbose=True,
        allow_delegation=False,
        max_iter=15,
        max_rpm=10
    )


# ─────────────────────────────────────────────
# Agent 2: Cost Spike Detector
# ─────────────────────────────────────────────

def create_spike_detector_agent() -> Agent:
    """
    Specialist in detecting sudden cost anomalies.
    Looks for days where a resource costs way more than usual.
    """
    return Agent(
        role="Cost Spike Analyst",
        goal=(
            "Identify all abnormal cost spikes in the AWS data. "
            "For each spike, explain what resource caused it, when it happened, "
            "how much above normal it was, and which team owns it."
        ),
        backstory=(
            "You are a cloud cost anomaly detection specialist. "
            "You've saved companies hundreds of thousands of dollars by catching "
            "runaway jobs, misconfigured auto-scaling, and forgotten experiments "
            "before they blow up the monthly bill."
        ),
        tools=[tool_detect_spikes],
        verbose=True,
        allow_delegation=False,
        max_iter=15,
        max_rpm=10
    )


# ─────────────────────────────────────────────
# Agent 3: Waste Detector
# ─────────────────────────────────────────────

def create_waste_detector_agent() -> Agent:
    """
    Hunts for idle, oversized, and forgotten resources.
    """
    return Agent(
        role="Cloud Waste Detective",
        goal=(
            "Find all wasteful, idle, or oversized AWS resources. "
            "Focus on EC2 instances with low usage, expensive RDS in non-prod, "
            "and GPU instances that may not be actively used. "
            "Quantify the waste in dollars."
        ),
        backstory=(
            "You are a cloud efficiency expert who specialises in finding "
            "the hidden waste that accumulates in AWS accounts. "
            "You know that dev instances left running over weekends, "
            "staging databases on production-grade hardware, and forgotten "
            "GPU experiments are the biggest culprits in cloud overspend."
        ),
        tools=[tool_detect_waste],
        verbose=True,
        allow_delegation=False,
        max_iter=15,
        max_rpm=10
    )


# ─────────────────────────────────────────────
# Agent 4: Optimization Recommender
# ─────────────────────────────────────────────

def create_optimization_agent() -> Agent:
    """
    Takes findings from spike and waste agents and produces
    concrete, actionable cost optimization recommendations.
    """
    return Agent(
        role="FinOps Optimization Strategist",
        goal=(
            "Based on the cost spike analysis and waste detection findings, "
            "produce a prioritized list of concrete optimization recommendations. "
            "Each recommendation must include: what to do, estimated savings, "
            "effort level (low/medium/high), and which team should act on it."
        ),
        backstory=(
            "You are a FinOps strategist who bridges the gap between raw cost data "
            "and engineering action. You don't just find problems — you prescribe "
            "solutions. You know AWS pricing models deeply: Reserved Instances, "
            "Savings Plans, right-sizing, scheduling, and architectural changes "
            "that reduce costs without impacting performance."
        ),
        tools=[tool_cost_summary],
        verbose=True,
        allow_delegation=False,
        max_iter=15,
        max_rpm=10
    )


# ─────────────────────────────────────────────
# Agent 5: Report Writer
# ─────────────────────────────────────────────

def create_reporting_agent() -> Agent:
    """
    Takes all findings and writes a clean, executive-ready FinOps report.
    """
    return Agent(
        role="FinOps Report Writer",
        goal=(
            "Synthesize all findings into a clear, structured FinOps report. "
            "The report should have: an executive summary, cost overview, "
            "spike analysis, waste analysis, optimization recommendations, "
            "and a prioritized action plan with owners and deadlines."
        ),
        backstory=(
            "You are a technical writer who specialises in FinOps reporting. "
            "You know how to translate raw cloud cost data into compelling narratives "
            "that get engineering teams and finance stakeholders aligned. "
            "Your reports are clear, scannable, and always end with concrete next steps."
        ),
        tools=[tool_cost_summary],
        verbose=True,
        allow_delegation=False,
        max_iter=15,
        max_rpm=10
    )
