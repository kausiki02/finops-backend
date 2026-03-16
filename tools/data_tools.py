"""
tools/data_tools.py
-------------------
Pure Python functions (tools) that agents can call.
Each function does ONE job clearly.
"""

import pandas as pd
import json
from pathlib import Path

DATA_PATH = Path(__file__).parent.parent / "data" / "aws_costs.csv"


def load_cost_data() -> str:
    """Load AWS cost CSV and return as JSON string for agents to read."""
    df = pd.read_csv(DATA_PATH)
    return df.to_json(orient="records")


def detect_cost_spikes(threshold_multiplier: float = 2.0) -> str:
    """
    Detect days where a service cost spiked above normal.
    A spike = cost is threshold_multiplier times the average for that service.
    Returns JSON list of spike events.
    """
    df = pd.read_csv(DATA_PATH)

    # Group by service + resource, get daily costs
    daily = df.groupby(["date", "service", "resource_id"])["cost_usd"].sum().reset_index()

    # Calculate average cost per resource
    avg_cost = daily.groupby("resource_id")["cost_usd"].mean().reset_index()
    avg_cost.columns = ["resource_id", "avg_cost"]

    # Merge and find spikes
    merged = daily.merge(avg_cost, on="resource_id")
    merged["spike_ratio"] = merged["cost_usd"] / merged["avg_cost"]
    spikes = merged[merged["spike_ratio"] >= threshold_multiplier]

    result = []
    for _, row in spikes.iterrows():
        result.append({
            "date": row["date"],
            "service": row["service"],
            "resource_id": row["resource_id"],
            "cost_usd": round(row["cost_usd"], 2),
            "avg_cost": round(row["avg_cost"], 2),
            "spike_ratio": round(row["spike_ratio"], 2)
        })

    return json.dumps(result, indent=2)


def detect_idle_resources() -> str:
    """
    Detect potentially wasted/idle resources:
    - EC2 instances running < 8 hours/day (likely forgotten dev instances)
    - RDS instances in staging/dev environments
    - S3 buckets with sudden cost spikes (data accumulation)
    Returns JSON list of idle/wasteful resources.
    """
    df = pd.read_csv(DATA_PATH)
    waste = []

    # EC2 instances with low usage hours
    ec2 = df[df["service"] == "EC2"]
    low_usage = ec2[ec2["usage_hours"] < 8]
    for _, row in low_usage.iterrows():
        waste.append({
            "type": "idle_ec2",
            "resource_id": row["resource_id"],
            "date": row["date"],
            "usage_hours": row["usage_hours"],
            "cost_usd": row["cost_usd"],
            "environment": row["environment"],
            "team": row["team"],
            "reason": f"EC2 only ran {row['usage_hours']}hrs — possibly forgotten"
        })

    # RDS in non-production environments
    rds = df[df["service"] == "RDS"]
    rds_waste = rds[rds["environment"] != "production"]
    for _, row in rds_waste.drop_duplicates("resource_id").iterrows():
        total_cost = rds_waste[rds_waste["resource_id"] == row["resource_id"]]["cost_usd"].sum()
        waste.append({
            "type": "non_prod_rds",
            "resource_id": row["resource_id"],
            "environment": row["environment"],
            "team": row["team"],
            "total_cost_usd": round(total_cost, 2),
            "resource_type": row["resource_type"],
            "reason": f"Expensive RDS ({row['resource_type']}) running in {row['environment']} — consider downsizing or scheduling"
        })

    # Large GPU instances (p3 family) — very expensive
    gpu = df[df["resource_type"].str.startswith("p3")]
    for _, row in gpu.drop_duplicates("resource_id").iterrows():
        total = gpu[gpu["resource_id"] == row["resource_id"]]["cost_usd"].sum()
        waste.append({
            "type": "expensive_gpu",
            "resource_id": row["resource_id"],
            "resource_type": row["resource_type"],
            "team": row["team"],
            "total_cost_usd": round(total, 2),
            "reason": f"GPU instance {row['resource_type']} — verify it's actively needed"
        })

    return json.dumps(waste, indent=2)


def get_cost_summary() -> str:
    """
    Get a high-level summary of costs:
    - Total spend
    - Spend by service
    - Spend by team
    - Spend by environment
    - Daily trend
    """
    df = pd.read_csv(DATA_PATH)

    summary = {
        "total_cost_usd": round(df["cost_usd"].sum(), 2),
        "by_service": df.groupby("service")["cost_usd"].sum().round(2).to_dict(),
        "by_team": df.groupby("team")["cost_usd"].sum().round(2).to_dict(),
        "by_environment": df.groupby("environment")["cost_usd"].sum().round(2).to_dict(),
        "daily_total": df.groupby("date")["cost_usd"].sum().round(2).to_dict(),
        "most_expensive_resource": df.groupby("resource_id")["cost_usd"]
            .sum().idxmax(),
        "date_range": {
            "start": df["date"].min(),
            "end": df["date"].max()
        }
    }

    return json.dumps(summary, indent=2)
