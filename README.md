# Smart Roster Management System

> **DATASTRAW Tech Internship Assessment Test**  
> An enterprise-grade, browser-based intelligent roster management application built for customer experience & operations teams managing multi-brand D2C accounts.

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-teal.svg)](https://fastapi.tiangolo.com/)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-v3.4-38bdf8.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/Tests-9%20Passing-brightgreen.svg)]()

---

## 🌟 Executive Summary

In fast-paced D2C operations, managing rosters across 30+ employees, multiple brands, operational pods, and diverse working processes is a constraint satisfaction problem. 

This application bridges the gap between **client operating requirements** (e.g., 365-day Customer Support, 6-day NDR resolution) and **employee schedules** (statutory weekly offs, planned leaves, comp-offs, and fair fatigue limits). It eliminates the operational risk of coverage gaps on single-resource brands and provides operations managers with real-time conflict detection, ranked backup recommendations, and multi-level stakeholder views.

---

## 🚀 Key Features

### 1. Multi-Level Roster Views
- **Company-Wide Matrix:** Interactive monthly grid displaying all 32 team members across 30 days with color-coded status badges (`W` Working, `BK` Backup, `WO` Weekly Off, `LV` Planned Leave, `CO` Comp Off, `H` Public Holiday), pod lead indicators, and live working day summaries.
- **Pod-Wise View:** Grouped breakdown by operational pod (Alpha, Beta, Gamma, Delta), displaying Pod Leads, team sizes, and real-time pod operational health scores.
- **Brand Coverage View:** Day-by-day operational health matrix for all 14 brands, showing operating rules (`365_DAYS`, `NO_PUBLIC_HOLIDAYS`, `WEEKDAYS_AND_SAT`, `STANDARD_WEEKDAYS`), process-level requirements, and color-coded status indicators (Covered / Gap / Understaffed / Off).
- **Process-Wise View:** Cross-brand staffing distribution across Customer Support (CS), Abandoned Cart Conversions (ACC), Non-Delivery Reports (NDR), and Retention & Loyalty (RET).
- **Employee-Wise Profile:** Individual view displaying certified skills, pod assignment, primary brand accounts, statutory leave balances, and day-by-day schedule breakdown.

### 2. Constraint Satisfaction & Conflict Detection Engine
- Evaluates **Hard Constraints** (statutory leaves, unstaffed operating days, consecutive work days > 6) and **Soft Constraints** (preferred weekly off day, balanced weekend shifts).
- Real-time audit flags critical coverage gaps (`0 active staff on operating day`) vs warning understaffing (`fewer than required staff`).
- Explains the exact operational root-cause and suggests actionable remediation rather than silently generating invalid schedules.

### 3. Assisted Autonomy & Smart Backup Recommender
- When a gap or employee absence occurs, the engine scores and ranks potential backup candidates using:
  1. Process certification match (mandatory)
  2. Same-pod affinity (+15 pts)
  3. Availability status on target date (+12 pts if on off-day, +20 pts if on duty with open capacity)
  4. Floater / unassigned capacity (+10 pts)
  5. Weekly hour / consecutive shift limits to prevent fatigue
- Provides a **1-Click "Assign Backup"** button that resolves the conflict instantly.
- **Auto-Resolve Gaps:** One-click automated rebalancer that schedules cross-pod backups across all detected gaps in seconds.

### 4. Interactive Live Cell Editor & Real-Time Re-Validation
- Click any cell in the company matrix to modify status (`WORKING`, `WEEKLY_OFF`, `PLANNED_LEAVE`, `COMP_OFF`, `HOLIDAY_OFF`) with manager override notes.
- Automatically re-evaluates the entire roster constraints upon saving.

### 5. "What-If" Dynamic Change Simulator
- Demonstrates handling unscheduled leaves or availability changes post-generation (Section 3.F).
- Simulates sudden absence for single-resource dedicated operators (e.g. GlowSkin Care) vs multi-resource shared accounts (e.g. Apex Athleisure), highlighting the immediate impact and presenting ranked backup solutions.

### 6. Central Database & Management (CRUD)
- Pre-seeded realistic dataset with 32 employees, 14 brands, 4 pods, public holidays, and planned leaves.
- Dedicated configuration manager tab to inspect all core entities.
- One-click benchmark database reset button.

### 7. Exporting
- **Excel Export (.xlsx):** Clean formatted spreadsheet with header styling, colored shift cells, and total hours summary using OpenPyXL.
- **CSV Export:** Standard table export ready for integration with Google Sheets or BI dashboards.

---

## 🛠️ Tech Stack & Architecture

- **Backend:** Python 3.11+, FastAPI (high performance ASGI async framework), Pydantic v2 (data modeling & validation).
- **Data & Scheduling Engines:** Deterministic constraint solver, heuristic backup recommender, Pandas, OpenPyXL.
- **Frontend:** Single Page Application (SPA), Tailwind CSS, Lucide Icons, Vanilla JavaScript (zero node build step required).
- **Testing:** Pytest, HTTPX test client (9 automated test cases covering models, scheduler, auto-rebalance, and REST API).
- **Containerization:** Docker & Docker Compose compatible.

---

## 💻 Local Setup & Installation

### Prerequisites
- Python 3.10, 3.11, 3.12, or 3.13 installed on your machine.
- Git.

### 1. Clone the Repository
```bash
git clone <your-github-repo-url>
cd "Roster Management"
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Automated Test Suite
```bash
pytest backend/ -v
```

### 5. Start the Application
```bash
python run.py
# or
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Open your browser and navigate to: **`http://127.0.0.1:8000`**

---

## 🌐 Cloud Deployment Guide

The application is containerized and ready for 1-click deployment on platforms like Render, Railway, Fly.io, or Hugging Face Spaces:

### Option A: Railway / Render
1. Link your GitHub repository.
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn backend.main:app --host 0.0.0.0 --port 8000`

### Option B: Docker
```bash
docker build -t smart-roster-system .
docker run -p 8000:8000 smart-roster-system
```

---

## 🧠 Section 8: Tell Us How You Think

### 1. How did you model employees, brands, processes, pods, and their relationships?
We decoupled **client operational demands** from **employee work capacity**:
- **`Brand`**: Encapsulates client identity, operational pod affiliation, operating calendar (`365_DAYS`, `NO_PUBLIC_HOLIDAYS`, `WEEKDAYS_AND_SAT`, `STANDARD_WEEKDAYS`), and process-level staffing quotas (`min_staffing`, `weekend_min_staffing`).
- **`Employee`**: Models individual human capacity: pod assignment, leadership role (`is_pod_lead`), certified process skills, weekly off day patterns, preferred off days, and maximum weekly shifts (5–6 days).
- **`BrandAssignment`**: Represents the many-to-many relationship where an employee can manage specific processes across one or multiple brands.
- **`Pod`**: Groups teams under a dedicated `Pod Lead`, establishing organizational hierarchy, escalation channels, and priority boundaries for backup resource sharing.
- **`ShiftStatus`**: Enumerates discrete states (`WORKING`, `WEEKLY_OFF`, `PLANNED_LEAVE`, `COMP_OFF`, `HOLIDAY_OFF`).

### 2. How does your system generate a roster and determine whether it satisfies the required constraints?
Roster generation executes in three distinct phases:
1. **Baseline Phase:** Applies statutory leave entries (`PlannedLeave`) and public holidays according to brand calendar policies, then maps employee weekly off patterns.
2. **Coverage Audit Phase:** Iterates through every day of the month for every brand and process. Determines whether the brand is operational that day (accounting for weekends and holidays) and aggregates all active `WORKING` personnel covering that brand and process.
3. **Constraint Validation Phase:** Categorizes constraint checks into **Hard Constraints** (statutory leave violations, unstaffed operating days, overwork exceeding 6 consecutive days) and **Soft Constraints** (preferred off-day mismatches). If requirements are not satisfied, the engine generates an explicit `Conflict` object with severity, explanation, and candidate recommendations.

### 3. How did you handle the difference between single-resource brands and brands with multiple employees?
- **Single-Resource Brands (~80% of accounts):** A single dedicated employee handles all processes (e.g. Priya Sharma on GlowSkin Care). Because the brand operates 365 days or 6 days a week, the operator's statutory weekly offs or approved leaves inevitably create coverage gaps. The system tags these accounts as `⚡ Single-Resource Brand` and automatically triggers floater/backup search protocols whenever the primary operator is off duty.
- **Multi-Resource Brands (~20% of accounts):** Multiple specialists (e.g. Apex Athleisure with 3 staff across CS, ACC, NDR; Pulse Electronics with 2 overlapping CS agents) share duties. If one specialist is absent, the engine first evaluates whether remaining assigned team members possess cross-functional skills to absorb the shift before searching for external floaters.

### 4. What happens when an employee manages all processes for a brand but is unavailable on a required working day?
When an operator (e.g., Priya on GlowSkin Care) is marked unavailable:
1. The validation engine flags a **CRITICAL COVERAGE GAP** on that date.
2. The UI displays an unstaffed red alert in the Brand Coverage matrix.
3. The **Smart Backup Recommender** filters all 32 employees to find candidates possessing the required skills.
4. Candidates are scored based on:
   - Same-pod affinity (+15 pts)
   - Designated floater status (+10 pts)
   - Active shift with open capacity (+20 pts) or scheduled off-day eligible for swap (+12 pts)
   - Fatigue checks (ensuring they have not worked >6 consecutive days)
5. The Operations Manager can resolve the gap with a **1-Click "Assign Backup"** action or trigger **Auto-Resolve**.

### 5. How does your system handle conflicting requirements or insufficient staffing?
The system never fails silently or produces a fictional valid schedule when hard constraints conflict. Instead:
- It maintains the integrity of approved leaves (labor law / statutory compliance takes precedence over client coverage).
- It explicitly logs an actionable `Conflict` entry explaining *why* the gap exists (e.g., "GlowSkin Care operates 365 days, required staffing = 1 CS, 0 staff available due to planned leave").
- It presents candidate trade-offs: either allocate a cross-pod floater, swap an off-day with comp-off compensation, or alert management that client SLA requires temporary relaxation.

### 6. Which parts of the process did you automate, and which did you leave under human control? Why?
- **Automated:**
  - Ingestion of approved leaves, holidays, and brand operating calendars.
  - Multi-constraint validation and conflict detection.
  - Floater ranking and score computation.
  - Batch rebalancing when requested.
- **Human Control:**
  - Manual shift override via the cell editor.
  - Final approval to publish or commit backup assignments.
  - Resolution of edge-case conflicts where no certified backup exists in the company.
- **Rationale:** Operational scheduling in client-facing BPO/D2C services involves human context (operator fatigue, interpersonal dynamics, client sensitivity) that automated heuristics cannot fully capture. We built an **Assisted Intelligence** workflow where algorithms handle computational heavy lifting while humans retain supervisory authority.

### 7. If the company doubled its team and brand count, what would you change about your solution?
1. **Integer Linear Programming (ILP) Solver:** Migrate from our heuristic priority queue to an exact ILP solver (such as Google OR-Tools or PuLP) to find globally optimal cost/fairness distributions within seconds.
2. **Distributed Persistence:** Transition from the local JSON/SQLite datastore to PostgreSQL with Row-Level Security (RLS) and Prisma/SQLAlchemy.
3. **Role-Based Access Control (RBAC):** Provide Pod Leads with permission to edit only their pod members, while Operations Managers retain company-wide publishing privileges.
4. **WebSocket Push Notifications:** Stream live conflict updates to open manager sessions when employees submit emergency leave requests.

### 8. If you had one additional week to work on this, what would you improve first?
1. **Interactive Drag-and-Drop Shift Swapping:** Allow managers to drag one employee's shift onto another to perform instant swaps with automated compliance verification.
2. **Self-Service Employee Portal:** A lightweight mobile view where operators can submit shift trade requests, view personal schedules, and request comp-offs.
3. **Historical Fairness & Burnout Analytics:** An analytics dashboard tracking historical weekend distribution, overtime hours, and comp-off balances across employees over a 6-month trailing window.
4. **Direct Slack / WhatsApp Integration:** Webhook triggers notifying team members when their published monthly roster is finalized or when a backup shift is assigned.

---

## 🎬 3–5 Minute Demo Walkthrough Guide

When recording your demo video, follow this structured walkthrough:

1. **Introduction (30s):**
   - Introduce the problem: D2C customer operations managing 14 brands and 32 employees across 4 operational pods.
   - Point out the fundamental challenge: 80% single-resource accounts + 365-day brand calendars vs. 5-day human work weeks.
2. **Company Roster & Multi-Level Views (60s):**
   - Walk through the **Company Matrix**: 32 employees, 30 days, sticky headers, shift badges.
   - Switch to **Pod-Wise View**: Explain Alpha, Beta, Gamma, Delta pods and Pod Lead responsibilities.
   - Switch to **Brand Coverage View**: Highlight GlowSkin Care (365 days, single resource) vs. Apex Athleisure (multi-resource).
3. **Conflict Detection & Assisted Resolution (60s):**
   - Open **Conflicts & Gaps Hub**: Show how the system caught the coverage gaps during Priya's planned leave (Nov 12-14).
   - Show the **Smart Backup Recommendations**: Point out the match scoring and click **"Assign Backup"** to resolve the gap live.
4. **Handling Dynamic Changes ("What-If" Simulator) (60s):**
   - Navigate to **Change Simulator**: Select a single-resource operator, simulate an emergency absence, and submit.
   - Show how the engine immediately flags newly triggered brand gaps and provides ranked replacement options.
5. **Auto-Rebalance & Export (30s):**
   - Click **"Auto-Resolve Gaps"** in the top bar to show automated heuristic rebalancing.
   - Download the **Excel (.xlsx)** or **CSV** export to show spreadsheet deliverables.

---

## 📬 Submission Checklist

- [x] Working Application URL (Deployable via Docker / Render / Railway)
- [x] GitHub Repository with source code, setup instructions, and `.env.example`
- [x] Comprehensive answers to all 8 questions in README (Section 8)
- [x] Approach Note (`approach_note.md`) explaining architecture and trade-offs
- [x] Automated unit test suite with 100% pass rate (`pytest backend/ -v`)
- [x] Interactive browser application featuring all required views, conflict detection, cell editor, and change simulator
