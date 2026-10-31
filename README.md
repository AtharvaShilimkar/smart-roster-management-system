# Smart Roster Management System

> **DATASTRAW Tech Internship Assessment Test**\
> An enterprise-grade, browser-based intelligent roster management
> application built for customer experience & operations teams managing
> multi-brand D2C accounts.

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-teal.svg)](https://fastapi.tiangolo.com/)
[![Tailwind
CSS](https://img.shields.io/badge/TailwindCSS-v3.4-38bdf8.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/Tests-9%20Passing-brightgreen.svg)]()

------------------------------------------------------------------------

## 🔗 Project Links

-   **GitHub Repository:**
    https://github.com/AtharvaShilimkar/smart-roster-management-system
-   **Live Demo:**
    https://smart-roster-management-system-cs7w.onrender.com/

------------------------------------------------------------------------

## 🌟 Executive Summary

In fast-paced D2C operations, managing rosters across 30+ employees,
multiple brands, operational pods, and diverse working processes is a
constraint satisfaction problem.

This application bridges the gap between **client operating
requirements** (e.g., 365-day Customer Support, 6-day NDR resolution)
and **employee schedules** (statutory weekly offs, planned leaves,
comp-offs, and fair fatigue limits). It eliminates the operational risk
of coverage gaps on single-resource brands and provides operations
managers with real-time conflict detection, ranked backup
recommendations, and multi-level stakeholder views.

------------------------------------------------------------------------

## 🚀 Key Features

### 1. Multi-Level Roster Views

-   **Company-Wide Matrix:** Interactive monthly grid displaying all 32
    team members across 30 days with color-coded status badges (`W`
    Working, `BK` Backup, `WO` Weekly Off, `LV` Planned Leave, `CO` Comp
    Off, `H` Public Holiday), pod lead indicators, and live working day
    summaries.
-   **Pod-Wise View:** Grouped breakdown by operational pod (Alpha,
    Beta, Gamma, Delta), displaying Pod Leads, team sizes, and real-time
    pod operational health scores.
-   **Brand Coverage View:** Day-by-day operational health matrix for
    all 14 brands, showing operating rules (`365_DAYS`,
    `NO_PUBLIC_HOLIDAYS`, `WEEKDAYS_AND_SAT`, `STANDARD_WEEKDAYS`),
    process-level requirements, and color-coded status indicators
    (Covered / Gap / Understaffed / Off).
-   **Process-Wise View:** Cross-brand staffing distribution across
    Customer Support (CS), Abandoned Cart Conversions (ACC),
    Non-Delivery Reports (NDR), and Retention & Loyalty (RET).
-   **Employee-Wise Profile:** Individual view displaying certified
    skills, pod assignment, primary brand accounts, statutory leave
    balances, and day-by-day schedule breakdown.

### 2. Constraint Satisfaction & Conflict Detection Engine

-   Evaluates **Hard Constraints** (statutory leaves, unstaffed
    operating days, consecutive work days \> 6) and **Soft Constraints**
    (preferred weekly off day, balanced weekend shifts).
-   Real-time audit flags critical coverage gaps
    (`0 active staff on operating day`) vs warning understaffing
    (`fewer than required staff`).
-   Explains the exact operational root-cause and suggests actionable
    remediation rather than silently generating invalid schedules.

### 3. Assisted Autonomy & Smart Backup Recommender

-   When a gap or employee absence occurs, the engine scores and ranks
    potential backup candidates using:
    1.  Process certification match (mandatory)
    2.  Same-pod affinity (+15 pts)
    3.  Availability status on target date (+12 pts if on off-day, +20
        pts if on duty with open capacity)
    4.  Floater / unassigned capacity (+10 pts)
    5.  Weekly hour / consecutive shift limits to prevent fatigue
-   Provides a **1-Click "Assign Backup"** button that resolves the
    conflict instantly.
-   **Auto-Resolve Gaps:** One-click automated rebalancer that schedules
    cross-pod backups across all detected gaps in seconds.

### 4. Interactive Live Cell Editor & Real-Time Re-Validation

-   Click any cell in the company matrix to modify status (`WORKING`,
    `WEEKLY_OFF`, `PLANNED_LEAVE`, `COMP_OFF`, `HOLIDAY_OFF`) with
    manager override notes.
-   Automatically re-evaluates the entire roster constraints upon
    saving.

### 5. "What-If" Dynamic Change Simulator

-   Demonstrates handling unscheduled leaves or availability changes
    post-generation (Section 3.F).
-   Simulates sudden absence for single-resource dedicated operators
    (e.g. GlowSkin Care) vs multi-resource shared accounts (e.g. Apex
    Athleisure), highlighting the immediate impact and presenting ranked
    backup solutions.

### 6. Central Database & Management (CRUD)

-   Pre-seeded realistic dataset with 32 employees, 14 brands, 4 pods,
    public holidays, and planned leaves.
-   Dedicated configuration manager tab to inspect all core entities.
-   One-click benchmark database reset button.

### 7. Exporting

-   **Excel Export (.xlsx):** Clean formatted spreadsheet with header
    styling, colored shift cells, and total hours summary using
    OpenPyXL.
-   **CSV Export:** Standard table export ready for integration with
    Google Sheets or BI dashboards.

------------------------------------------------------------------------

## 🛠️ Tech Stack & Architecture

-   **Backend:** Python 3.11+, FastAPI (high performance ASGI async
    framework), Pydantic v2 (data modeling & validation).
-   **Data & Scheduling Engines:** Deterministic constraint solver,
    heuristic backup recommender, Pandas, OpenPyXL.
-   **Frontend:** Single Page Application (SPA), Tailwind CSS, Lucide
    Icons, Vanilla JavaScript (zero node build step required).
-   **Testing:** Pytest, HTTPX test client (9 automated test cases
    covering models, scheduler, auto-rebalance, and REST API).
-   **Containerization:** Docker & Docker Compose compatible.

------------------------------------------------------------------------

## 💻 Local Setup & Installation

### Prerequisites

-   Python 3.10, 3.11, 3.12, or 3.13 installed on your machine.
-   Git.

### 1. Clone the Repository

``` bash
git clone https://github.com/AtharvaShilimkar/smart-roster-management-system.git
cd smart-roster-management-system
```

### 2. Create and Activate a Virtual Environment

``` bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

``` bash
pip install -r requirements.txt
```

### 4. Run Automated Test Suite

``` bash
pytest backend/ -v
```

### 5. Start the Application

``` bash
python run.py
# or
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Open your browser and navigate to: **`http://127.0.0.1:8000`**

------------------------------------------------------------------------

## 🌐 Cloud Deployment Guide

The application is containerized and ready for 1-click deployment on
platforms like Render, Railway, Fly.io, or Hugging Face Spaces:

### Option A: Railway / Render

1.  Link your GitHub repository.
2.  Build command: `pip install -r requirements.txt`
3.  Start command: `uvicorn backend.main:app --host 0.0.0.0 --port 8000`

### Option B: Docker

``` bash
docker build -t smart-roster-system .
docker run -p 8000:8000 smart-roster-system
```

------------------------------------------------------------------------

## 🧠 Section 8: Tell Us How You Think

### 1. How did you model employees, brands, processes, pods, and their relationships?

I separated the needs of each brand from the people available to do the
work. This makes it easier to represent different operating schedules
and staffing needs without tying them to one specific employee.

-   **`Brand`** stores information about each client, its operating
    calendar (`365_DAYS`, `NO_PUBLIC_HOLIDAYS`, `WEEKDAYS_AND_SAT`, or
    `STANDARD_WEEKDAYS`), its pod, and the minimum staffing required for
    each process.
-   **`Employee`** represents a team member, including their pod,
    whether they are a pod lead, their certified skills, weekly-off
    preferences, and working limits.
-   **`BrandAssignment`** connects employees to the brands and processes
    they are qualified to support. It also allows an employee to work
    across more than one brand where appropriate.
-   **`Pod`** groups employees into teams and identifies the pod lead.
    This gives the system a clear structure when assigning work or
    looking for backup support.
-   **`ShiftStatus`** defines the possible daily states, such as
    `WORKING`, `WEEKLY_OFF`, `PLANNED_LEAVE`, `COMP_OFF`, and
    `HOLIDAY_OFF`.

This structure keeps the model flexible: brand requirements can change
without having to redesign how employees and teams are represented.

### 2. How does your system generate a roster and determine whether it satisfies the required constraints?

The roster is built in stages so that employee availability and brand
coverage can be checked before the schedule is treated as valid.

1.  **Set the baseline:** The system applies recorded planned leaves and
    public holidays, then accounts for each employee's weekly-off
    pattern.
2.  **Check coverage:** For each day of the month, it checks which
    brands and processes are operating and counts the employees
    scheduled to work on them.
3.  **Validate the roster:** It checks important rules, including
    approved leave, required staffing, and limits on consecutive working
    days. It also checks preferences such as preferred weekly-off days.

When a requirement is not met, the system records a `Conflict` with its
severity and an explanation. Where possible, it also provides potential
backup candidates, helping the manager understand both the problem and
the available next steps.

### 3. How did you handle the difference between single-resource brands and brands with multiple employees?

The main difference is how much backup a brand can draw on internally.

-   **Single-resource brands:** Some brands depend on one dedicated
    employee for their processes. If that person is on weekly off or
    approved leave while the brand is operating, a coverage gap can
    arise. The system identifies these cases and looks for a suitably
    skilled backup or floater.
-   **Multi-resource brands:** Other brands have several employees
    sharing the work. When one person is unavailable, the system first
    considers whether the remaining assigned employees have the skills
    and capacity to cover the work. If they cannot, it searches for
    suitable backup support outside that group.

This approach avoids treating every absence the same way and helps
managers focus on the brands most at risk of losing coverage.

### 4. What happens when an employee manages all processes for a brand but is unavailable on a required working day?

The system first checks whether the brand still has enough qualified
staff for that day. If the only assigned employee is unavailable and the
brand must remain operational, it flags a critical coverage gap and
displays the issue in the Brand Coverage view.

It then looks across the workforce for employees who have the required
process skills. Potential backups are ranked using factors such as:

-   Whether they belong to the same pod.
-   Whether they are designated as a floater.
-   Whether they are available or have spare capacity on that date.
-   Whether assigning them would exceed working-day or fatigue limits.

The manager can review the suggestions and assign a backup, or use
**Auto-Resolve Gaps** to attempt to rebalance multiple gaps. The aim is
to make the issue visible and provide a practical way to address it,
rather than hiding the gap in the roster.

### 5. How does your system handle conflicting requirements or insufficient staffing?

Sometimes there simply are not enough qualified employees to meet every
requirement. In those cases, the system should make the conflict clear
rather than present an unrealistic roster as valid.

Approved leave and important working limits are preserved during
validation. The system records the reason for a gap---for example, a
brand is open every day but its only qualified employee is on planned
leave---and highlights the affected coverage.

It can then help the manager consider options such as assigning a
qualified floater from another pod or reviewing whether an off-day
change is appropriate. If no suitable option is available, the remaining
gap needs to be escalated to the operations manager so that any
service-level exception is handled deliberately.

### 6. Which parts of the process did you automate, and which did you leave under human control? Why?

I automated the repetitive checks and calculations, while keeping
decisions that need operational judgement with the manager.

**Automated tasks include:** - Applying recorded leave, holiday, and
brand-calendar information. - Checking staffing requirements and
identifying conflicts. - Ranking potential backup employees. -
Attempting to rebalance multiple gaps when the manager requests it.

**Human-controlled tasks include:** - Editing a shift manually and
adding an override note. - Reviewing and confirming backup
assignments. - Deciding what to do when no suitable qualified backup is
available.

The reason for this split is that a roster is not just a mathematical
problem. Client priorities, employee circumstances, and operational
context can all affect the right decision. The system helps managers
make decisions faster, but it does not remove their responsibility for
reviewing important changes.

### 7. If the company doubled its team and brand count, what would you change about your solution?

If the workforce and number of brands grew significantly, I would focus
first on making scheduling more scalable, reliable, and easier to manage
across teams.

1.  **Use a more advanced optimization solver:** I would evaluate an
    Integer Linear Programming solver such as Google OR-Tools or PuLP to
    handle a larger number of scheduling constraints and balance
    coverage with fairness more systematically.
2.  **Move to a production database:** I would replace local file-based
    storage with PostgreSQL and use a database layer such as SQLAlchemy.
    This would make persistent data, concurrent access, and future
    integrations easier to manage.
3.  **Add role-based access control:** Pod leads could manage their own
    teams, while operations managers would retain access to company-wide
    scheduling and publishing.
4.  **Add live notifications:** WebSocket updates could notify managers
    about new conflicts or emergency leave requests without requiring
    them to refresh the page.

These changes would address the likely pressure points as the system
grows: scheduling complexity, data reliability, access control, and
timely communication.

### 8. If you had one additional week to work on this, what would you improve first?

I would prioritize improvements that make the roster easier for managers
and employees to use in everyday operations.

1.  **Drag-and-drop shift swapping:** Let managers move or swap shifts
    directly in the roster, with the system checking constraints before
    the change is accepted.
2.  **Employee self-service portal:** Give employees a mobile-friendly
    way to view their schedules and submit shift-swap or comp-off
    requests.
3.  **Fairness and workload analytics:** Track weekend assignments,
    overtime, and comp-off balances over time so managers can spot
    uneven workloads earlier.
4.  **Notifications through Slack or WhatsApp:** Notify employees when
    the monthly roster is published or when a backup assignment affects
    them.

I would start with shift swapping because it builds directly on the
existing roster grid and could reduce the time managers spend making
routine schedule changes.
