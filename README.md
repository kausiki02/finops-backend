# 🤖 FinOps Multi-Agent System

A production-style AI agent system that analyses AWS costs using **5 specialized agents** built with **CrewAI**, exposed via a **FastAPI** API.

---

## 🏗️ Architecture

```
finops-agent/
├── agents/
│   ├── finops_agents.py     ← The 5 AI agents defined here
│   └── finops_crew.py       ← Crew assembly + task definitions
├── tools/
│   └── data_tools.py        ← Python functions agents can call
├── api/
│   └── main.py              ← FastAPI app (HTTP endpoints)
├── data/
│   └── aws_costs.csv        ← Mock AWS cost data
├── test_tools.py            ← Test your tools first
├── requirements.txt
└── .env.example
```

---

## 🤖 The 5 Agents

| Agent | Role | What it does |
|-------|------|--------------|
| **Supervisor** | FinOps Supervisor | Loads data, produces cost overview |
| **Spike Detector** | Cost Spike Analyst | Finds abnormal cost spikes |
| **Waste Detector** | Cloud Waste Detective | Finds idle/oversized resources |
| **Optimizer** | Optimization Strategist | Generates savings recommendations |
| **Reporter** | Report Writer | Writes the final FinOps report |

Agents run **sequentially** — each agent sees the output of all previous agents.

---

## 🚀 Setup (Step by Step)

### Step 1 — Clone / create project folder
```bash
cd finops-agent
```

### Step 2 — Create virtual environment
```bash
python -m venv venv

# Mac/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Set up your API key
```bash
cp .env.example .env
# Open .env and add your Anthropic API key
```

### Step 5 — Test tools first (no agents yet, just fast)
```bash
python test_tools.py
```
You should see cost summaries, spikes, and waste items printed out.

### Step 6 — Start the API
```bash
uvicorn api.main:app --reload
```

### Step 7 — Hit the endpoints

**Quick data endpoints (instant):**
```bash
# Cost summary
curl http://localhost:8000/summary

# Spike detection
curl http://localhost:8000/spikes

# Waste detection
curl http://localhost:8000/waste
```

**Full AI analysis (1-3 mins, all 5 agents run):**
```bash
curl -X POST http://localhost:8000/analyze
```

**Auto-generated API docs:**
```
http://localhost:8000/docs
```

---

## 🧠 How the Agents Work

```
User → POST /analyze
         ↓
   Supervisor Agent
   (loads data, overviews spend)
         ↓
   Spike Detector Agent
   (finds cost anomalies)
         ↓
   Waste Detector Agent
   (finds idle resources)
         ↓
   Optimization Agent
   (generates recommendations)
         ↓
   Reporter Agent
   (writes final Markdown report)
         ↓
User ← Complete FinOps Report
```

---

## 📊 What the Mock Data Contains

The `data/aws_costs.csv` has 10 days of AWS costs with intentional problems planted:

| Problem | Resource | Details |
|---------|----------|---------|
| 💥 S3 cost spike | `bucket-logs` | Jan 6: jumped from ~$3 to $18.90 |
| 💥 Lambda spike | `fn-processor` | Jan 8: jumped from ~$1.20 to $12.80 |
| 💥 GPU added | `i-005` | Jan 9: $185/day p3.8xlarge appeared |
| ♻️ Idle EC2s | `i-004`, `i-006`, `i-007` | Only 2-4 hrs/day usage |
| ♻️ Staging RDS | `db-002` | Expensive db.r5.large in staging |
| ♻️ GPU waste | `i-003`, `i-005` | p3 GPU instances running daily |

---

## 🔧 Extending the System

**Add a new tool:**
```python
# tools/data_tools.py
def check_reserved_instance_coverage() -> str:
    """Check what % of EC2 usage is covered by Reserved Instances."""
    # your logic here
    return json.dumps(result)
```

**Add a new agent:**
```python
# agents/finops_agents.py
def create_reserved_instance_agent() -> Agent:
    return Agent(
        role="Reserved Instance Analyst",
        goal="Find opportunities to save with Reserved Instances",
        ...
    )
```

**Add a new API endpoint:**
```python
# api/main.py
@app.get("/reserved-instances")
def check_ri_coverage():
    ...
```

---

## 🌐 Deploying to Production

**Option 1 — Railway (easiest)**
```bash
# Push to GitHub, connect Railway, done
railway up
```

**Option 2 — Docker**
```dockerfile
FROM python:3.11
COPY . .
RUN pip install -r requirements.txt
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Option 3 — AWS Lambda**
Use Mangum to wrap FastAPI for Lambda:
```bash
pip install mangum
```
```python
from mangum import Mangum
handler = Mangum(app)
```
