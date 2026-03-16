"""
test_tools.py
-------------
Run this FIRST to verify your data tools work correctly
before launching the full multi-agent system.

Usage:
    python test_tools.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import json
from tools.data_tools import get_cost_summary, detect_cost_spikes, detect_idle_resources

def test_all_tools():
    print("=" * 60)
    print("🧪 Testing FinOps Data Tools")
    print("=" * 60)

    # Test 1: Cost Summary
    print("\n📊 TEST 1: Cost Summary")
    print("-" * 40)
    summary = json.loads(get_cost_summary())
    print(f"✅ Total Spend:       ${summary['total_cost_usd']}")
    print(f"✅ Date Range:        {summary['date_range']['start']} → {summary['date_range']['end']}")
    print(f"✅ Top Resource:      {summary['most_expensive_resource']}")
    print(f"✅ By Service:        {summary['by_service']}")
    print(f"✅ By Team:           {summary['by_team']}")
    print(f"✅ By Environment:    {summary['by_environment']}")

    # Test 2: Spike Detection
    print("\n🚨 TEST 2: Cost Spike Detection")
    print("-" * 40)
    spikes = json.loads(detect_cost_spikes())
    print(f"✅ Spikes found: {len(spikes)}")
    for s in spikes:
        print(f"   • {s['resource_id']} on {s['date']}: ${s['cost_usd']} (avg ${s['avg_cost']}, {s['spike_ratio']}x)")

    # Test 3: Waste Detection
    print("\n♻️  TEST 3: Waste Detection")
    print("-" * 40)
    waste = json.loads(detect_idle_resources())
    print(f"✅ Waste items found: {len(waste)}")
    for w in waste:
        print(f"   • [{w['type']}] {w['resource_id']} — {w['reason']}")

    print("\n" + "=" * 60)
    print("✅ All tools working! You're ready to run the full agents.")
    print("=" * 60)
    print("\nNext steps:")
    print("  1. Run the API:          uvicorn api.main:app --reload")
    print("  2. Quick endpoints:      http://localhost:8000/summary")
    print("                           http://localhost:8000/spikes")
    print("                           http://localhost:8000/waste")
    print("  3. Full AI analysis:     POST http://localhost:8000/analyze")
    print("  4. API docs (auto):      http://localhost:8000/docs")

if __name__ == "__main__":
    test_all_tools()
