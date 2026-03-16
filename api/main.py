"""
api/main.py
-----------
FastAPI app that exposes the FinOps multi-agent system as an HTTP API.

Endpoints:
  GET  /           → health check
  GET  /summary    → quick cost summary (no agents, just data tools)
  POST /analyze    → run the full multi-agent FinOps analysis
  GET  /spikes     → just spike detection (fast)
  GET  /waste      → just waste detection (fast)
"""

import sys
import os
from pathlib import Path

# Make sure Python can find our modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
import json
from datetime import datetime

from tools.data_tools import (
    get_cost_summary,
    detect_cost_spikes,
    detect_idle_resources
)

app = FastAPI(
    title="FinOps Multi-Agent API",
    description="AI-powered AWS cost analysis using a multi-agent system built with CrewAI",
    version="1.0.0"
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# Response Models
# ─────────────────────────────────────────────

class AnalysisResponse(BaseModel):
    status: str
    timestamp: str
    report: str


class SummaryResponse(BaseModel):
    status: str
    timestamp: str
    data: dict


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.get("/")
def health_check():
    """Check if the API is alive."""
    return {
        "status": "healthy",
        "service": "FinOps Multi-Agent System",
        "timestamp": datetime.utcnow().isoformat(),
        "endpoints": ["/summary", "/spikes", "/waste", "/analyze"]
    }


@app.get("/summary")
def get_summary():
    """
    Get a quick cost summary.
    Fast — just reads data, no agents involved.
    """
    try:
        raw = get_cost_summary()
        data = json.loads(raw)
        return SummaryResponse(
            status="success",
            timestamp=datetime.utcnow().isoformat(),
            data=data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/spikes")
def get_spikes():
    """
    Detect cost spikes in the data.
    Fast — just data analysis, no agents involved.
    """
    try:
        raw = detect_cost_spikes()
        spikes = json.loads(raw)
        return {
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
            "spike_count": len(spikes),
            "spikes": spikes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/waste")
def get_waste():
    """
    Detect idle and wasteful resources.
    Fast — just data analysis, no agents involved.
    """
    try:
        raw = detect_idle_resources()
        waste = json.loads(raw)
        return {
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
            "waste_items_found": len(waste),
            "waste": waste
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze")
def run_full_analysis():
    """
    Run the FULL multi-agent FinOps analysis.

    This triggers all 5 agents:
    1. Supervisor    → loads and overviews data
    2. Spike Detector → finds cost anomalies
    3. Waste Detector → finds idle resources
    4. Optimizer     → generates recommendations
    5. Reporter      → writes the final report

    Note: This takes 1-3 minutes as agents think and collaborate.
    Returns a complete Markdown FinOps report.
    """
    try:
        # Import here so the API starts fast even if crewai loads slowly
        from agents.finops_crew import run_finops_analysis

        print(f"\n[{datetime.utcnow().isoformat()}] Starting multi-agent FinOps analysis...")
        report = run_finops_analysis()
        print(f"[{datetime.utcnow().isoformat()}] Analysis complete.")

        return AnalysisResponse(
            status="success",
            timestamp=datetime.utcnow().isoformat(),
            report=report
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ─────────────────────────────────────────────
# Run directly
# ─────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
