# Approach Note: Smart Roster Management System

**Author:** DATASTRAW AI / Engineering Candidate  
**Project:** Smart Roster Management System for Multi-Brand D2C Operations  
**Date:** October 2026  

---

## 1. Problem Understanding & Core Dilemma

In high-velocity D2C customer experience and operations, a naive calendar or digitized spreadsheet collapses because of the fundamental structural asymmetry between **client coverage requirements** and **employee work schedules**:
- **Brand Operating Calendars:** Many brands demand 365-day coverage (including Sundays and public holidays), 6-day coverage (Mon–Sat), or daily coverage without public holidays.
- **Team Structure (~80/20 Rule):** ~80% of client brands are single-resource accounts where a single dedicated operator manages all brand-specific processes (CS, NDR, ACC, Retention). The remaining ~20% of brands are staffed by 2 to 3 specialists with split or overlapping roles.
- **The Operational Trap:** An individual employee cannot work 7 days a week (statutory weekly offs, maximum 5–6 working days, planned leaves, comp-offs, and public holidays). Thus, whenever a single-resource operator takes their required weekly off or approved leave, the brand faces a **catastrophic coverage gap** unless an automated or assisted scheduling engine intervenes with qualified cross-pod backups or rotational floaters.

---

## 2. Solution Architecture

We implemented a decoupled, high-performance web architecture:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   Interactive Single Page Application                  │
│       Tailwind CSS • Lucide Icons • Real-time Multi-Level Views        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP / JSON REST
┌───────────────────────────────────▼────────────────────────────────────┐
│                       FastAPI Operational Engine                       │
│  ┌──────────────────────┐ ┌──────────────────────┐ ┌────────────────┐  │
│  │ Multi-Level Views &  │ │ Real-Time Conflict   │ │ Smart Floater  │  │
│  │ Interactive Editor   │ │ Detection Engine     │ │ & Rebalance    │  │
│  └──────────┬───────────┘ └──────────┬───────────┘ └───────┬────────┘  │
│             │                        │                     │           │
│  ┌──────────▼────────────────────────▼─────────────────────▼────────┐  │
│  │          Deterministic & Heuristic Constraint Engine             │  │
│  └───────────────────────────────────┬──────────────────────────────┘  │
└──────────────────────────────────────┼─────────────────────────────────┘
                                       │
┌──────────────────────────────────────▼─────────────────────────────────┐
│               Central Database & Seed Benchmark Store                  │
│       32 Employees • 14 Brands • 4 Operational Pods • 4 Processes      │
└────────────────────────────────────────────────────────────────────────┘
```

### Key Components:
1. **Domain Data Models (`backend/models.py`):**
   - Strictly typed Pydantic models distinguishing **Brand Operating Calendars** (`365_DAYS`, `NO_PUBLIC_HOLIDAYS`, `WEEKDAYS_AND_SAT`, `STANDARD_WEEKDAYS`) from **Employee Work Schedules** (`ShiftStatus`, `weekly_off_days`, `preferred_off_day`, `max_weekly_days`).
2. **Deterministic & Heuristic Scheduling Engine (`backend/scheduler.py`):**
   - **Phase 1 (Baseline Ingestion):** Ingests approved leaves, statutory public holidays, brand operating calendars, and weekly off preferences.
   - **Phase 2 (Coverage Gap Detection & Floater Allocation):** Identifies dates where operating brands lack required certified personnel. If auto-rebalance is enabled, ranks available floaters/off-duty peers and assigns them as backups.
   - **Phase 3 (Constraint & Labor Law Audit):** Runs full conflict evaluation.
3. **Real-Time Conflict Audit Engine (`backend/validator.py`):**
   - Evaluates Hard Constraints (statutory leaves, unstaffed operating days, overwork >6 consecutive days) and Soft Constraints (preferred off days, fair weekend distribution).
   - Generates actionable explanations and ranked backup recommendations with match scores.
4. **Rich Multi-Stakeholder UI (`frontend/`):**
   - **Company Matrix:** 32 employees × 30 days sticky grid with interactive cell editing.
   - **Pod-Wise View:** Pod health scores, team sizes, and Pod Lead tracking.
   - **Brand Coverage View:** Day-by-day status matrix (Covered / Gap / Understaffed / Off).
   - **Process View:** Cross-brand distribution of CS, ACC, NDR, and Retention.
   - **Employee Profile:** Individual monthly calendar, metrics, and skill qualifications.
   - **What-If Change Simulator:** Live demonstration of single-resource absence vs multi-resource redundancy with 1-click backup assignments.

---

## 3. Key Operational Decisions & Trade-Offs

1. **Deterministic Logic vs. Black-Box ML:**  
   Scheduling in customer operations requires auditability and strict compliance. Black-box ML could silently produce invalid rosters. We implemented a deterministic constraint satisfaction engine that either satisfies rules or clearly flags violations with operational explanations.
2. **Assisted Autonomy over Blind Automation:**  
   Rather than silently modifying schedules without human knowledge, our engine provides **Assisted Intelligence**:
   - The system flags gaps and recommends the top 5 ranked backup candidates based on Pod affinity, skill qualification, and workload.
   - The Operations Manager retains final approval to assign backups or trigger auto-rebalance.
3. **Real-Time Validation on Every Cell Edit:**  
   Every click or status update (`WORKING` ↔ `WEEKLY_OFF` ↔ `PLANNED_LEAVE`) immediately triggers the constraint engine, guaranteeing that managers never publish a roster with hidden coverage gaps.

---

## 4. How to Deploy

The application is containerized with Docker and can be deployed with 1 click to Railway, Render, Fly.io, or Hugging Face Spaces:
- **Port:** 8000
- **Command:** `uvicorn backend.main:app --host 0.0.0.0 --port 8000`
- Zero external database dependencies required (built-in persistent JSON/SQLite store with automatic benchmark seeding).
