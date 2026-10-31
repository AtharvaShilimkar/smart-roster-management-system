import calendar
from datetime import datetime
import io
import os
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
import pandas as pd
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

from backend.models import (
    RosterPlan, ShiftStatus, ManualShiftUpdateRequest, LeaveSimulationRequest,
    Conflict, Employee, Brand, Pod, PlannedLeave, PublicHoliday, QuickRebalanceRequest,
    DailyAssignment
)
from backend.database import db
from backend.scheduler import scheduler
from backend.validator import validate_roster, find_backup_candidates, is_brand_operating, get_required_staffing

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure default month (2026-11) roster exists
    if not db.get_roster("2026-11"):
        scheduler.generate_monthly_roster("2026-11", auto_resolve_gaps=False)
    yield

app = FastAPI(
    title="Smart Roster Management System",
    description="Intelligent enterprise roster scheduling, conflict detection, and coverage management for multi-brand D2C operations.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------------------------------------------------------
# Bootstrap & Meta Endpoints
# -----------------------------------------------------------------------------
@app.get("/api/bootstrap")
def get_bootstrap_data(month: str = "2026-11"):
    roster = db.get_roster(month)
    if not roster:
        roster = scheduler.generate_monthly_roster(month, auto_resolve_gaps=False)

    employees = db.list_employees()
    brands = db.list_brands()
    pods = db.list_pods()
    holidays = db.list_holidays()
    leaves = db.list_leaves()

    # Calculate summary KPIs
    total_shifts = sum(
        1 for emp_shifts in roster.assignments.values()
        for s in emp_shifts.values() if s.status == ShiftStatus.WORKING
    )
    critical_conflicts = len([c for c in roster.conflicts if c.severity == "CRITICAL"])
    warning_conflicts = len([c for c in roster.conflicts if c.severity == "WARNING"])

    # Calculate coverage compliance percentage
    year, m = map(int, month.split("-"))
    num_days = calendar.monthrange(year, m)[1]
    total_req_points = 0
    covered_req_points = 0
    holidays_map = {h.date: h for h in holidays}

    for day in range(1, num_days + 1):
        dt = datetime(year, m, day)
        date_str = dt.strftime("%Y-%m-%d")
        for b in brands:
            if is_brand_operating(b, dt, holidays_map):
                for p in b.processes:
                    req = get_required_staffing(b, p, dt)
                    total_req_points += req

    # Covered points = total required minus critical uncovered gaps
    uncovered_count = sum(
        1 for c in roster.conflicts if c.conflict_type in ("COVERAGE_GAP", "UNDERSTAFFED") and c.severity == "CRITICAL"
    )
    compliance = round(max(0, (total_req_points - uncovered_count) / max(total_req_points, 1)) * 100, 1)

    return {
        "current_month": month,
        "kpis": {
            "total_employees": len(employees),
            "total_brands": len(brands),
            "total_pods": len(pods),
            "scheduled_working_shifts": total_shifts,
            "critical_conflicts": critical_conflicts,
            "warning_conflicts": warning_conflicts,
            "coverage_compliance_pct": compliance
        },
        "pods": [p.model_dump() for p in pods],
        "brands": [b.model_dump() for b in brands],
        "employees": [e.model_dump() for e in employees],
        "holidays": [h.model_dump() for h in holidays],
        "leaves": [l.model_dump() for l in leaves],
        "roster": roster.model_dump()
    }


# -----------------------------------------------------------------------------
# Roster Management Endpoints
# -----------------------------------------------------------------------------
@app.get("/api/roster/{month}")
def get_roster(month: str):
    roster = db.get_roster(month)
    if not roster:
        roster = scheduler.generate_monthly_roster(month, auto_resolve_gaps=False)
    return roster


@app.post("/api/roster/generate")
def generate_roster(month: str = Query("2026-11"), auto_resolve_gaps: bool = Query(False)):
    roster = scheduler.generate_monthly_roster(month, auto_resolve_gaps=auto_resolve_gaps)
    return roster


@app.post("/api/roster/shift/update")
def update_shift(req: ManualShiftUpdateRequest):
    date_parts = req.date.split("-")
    month_str = f"{date_parts[0]}-{date_parts[1]}"
    roster = db.get_roster(month_str)
    if not roster:
        raise HTTPException(status_code=404, detail="Roster not found for month")

    if req.employee_id not in roster.assignments:
        raise HTTPException(status_code=404, detail="Employee not in roster")

    emp = db.get_employee(req.employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    brand_ids = req.brand_ids if req.brand_ids is not None else [ba.brand_id for ba in emp.brand_assignments]
    processes = req.processes if req.processes is not None else list(set([p for ba in emp.brand_assignments for p in ba.processes] or emp.skills))

    roster.assignments[req.employee_id][req.date] = DailyAssignment(
        employee_id=req.employee_id,
        date=req.date,
        status=req.status,
        brand_ids=brand_ids,
        processes=processes,
        is_backup=False,
        notes=req.notes or "Manually modified by Operations Manager"
    )

    # Re-validate
    year, m = map(int, month_str.split("-"))
    roster.conflicts = validate_roster(roster.assignments, year, m)
    roster.updated_at = datetime.now().isoformat()
    db.save_roster(roster)

    return {
        "status": "success",
        "updated_cell": roster.assignments[req.employee_id][req.date].model_dump(),
        "conflicts": [c.model_dump() for c in roster.conflicts]
    }


@app.post("/api/roster/resolve-conflict")
def resolve_conflict(conflict_id: str = Query(...), candidate_id: str = Query(...), month: str = Query("2026-11")):
    roster = db.get_roster(month)
    if not roster:
        raise HTTPException(status_code=404, detail="Roster not found")

    conflict = next((c for c in roster.conflicts if c.id == conflict_id), None)
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflict not found")

    cand_emp = db.get_employee(candidate_id)
    if not cand_emp:
        raise HTTPException(status_code=404, detail="Candidate employee not found")

    date_str = conflict.date
    cand_day = roster.assignments[candidate_id].get(date_str)
    if not cand_day:
        raise HTTPException(status_code=400, detail="Candidate date assignment not found")

    cand_day.status = ShiftStatus.WORKING
    cand_day.is_backup = True
    if conflict.brand_id and conflict.brand_id not in cand_day.brand_ids:
        cand_day.brand_ids.append(conflict.brand_id)
    if conflict.process and conflict.process not in cand_day.processes:
        cand_day.processes.append(conflict.process)
    cand_day.notes = f"Allocated backup for {conflict.brand_name} ({conflict.process})"

    year, m = map(int, month.split("-"))
    roster.conflicts = validate_roster(roster.assignments, year, m)
    roster.updated_at = datetime.now().isoformat()
    db.save_roster(roster)

    return {
        "status": "success",
        "message": f"Assigned {cand_emp.name} to {conflict.brand_name} on {conflict.date}",
        "roster": roster.model_dump()
    }


@app.post("/api/roster/simulate-leave")
def simulate_leave(req: LeaveSimulationRequest):
    """
    Demonstrates handling changes after a roster is generated:
    An employee requests unplanned / urgent leave.
    The system applies the leave, re-validates the roster, highlights newly created gaps,
    and returns ranked backup recommendations.
    """
    emp = db.get_employee(req.employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    date_parts = req.start_date.split("-")
    month_str = f"{date_parts[0]}-{date_parts[1]}"
    roster = db.get_roster(month_str)
    if not roster:
        raise HTTPException(status_code=404, detail="Roster not found")

    # Add planned leave
    leave_id = f"LV-SIM-{int(datetime.now().timestamp())}"
    sim_leave = PlannedLeave(
        id=leave_id,
        employee_id=req.employee_id,
        start_date=req.start_date,
        end_date=req.end_date,
        leave_type=req.leave_type,
        reason=req.reason,
        status="APPROVED"
    )
    db.add_leave(sim_leave)

    # Update employee's roster days
    s_dt = datetime.strptime(req.start_date, "%Y-%m-%d")
    e_dt = datetime.strptime(req.end_date, "%Y-%m-%d")
    curr = s_dt
    affected_dates = []

    while curr <= e_dt:
        d_str = curr.strftime("%Y-%m-%d")
        affected_dates.append(d_str)
        if req.employee_id in roster.assignments and d_str in roster.assignments[req.employee_id]:
            roster.assignments[req.employee_id][d_str].status = ShiftStatus.PLANNED_LEAVE
            roster.assignments[req.employee_id][d_str].notes = f"Urgent Leave: {req.reason}"
        curr += calendar.timedelta(days=1) if hasattr(calendar, "timedelta") else datetime.fromtimestamp(curr.timestamp() + 86400) - curr + curr

    # Re-validate
    year, m = map(int, month_str.split("-"))
    roster.conflicts = validate_roster(roster.assignments, year, m)
    roster.updated_at = datetime.now().isoformat()
    db.save_roster(roster)

    # Filter conflicts that directly involve this employee's brands/dates
    impacted_conflicts = [
        c for c in roster.conflicts
        if c.date in affected_dates and (
            any(ba.brand_id == c.brand_id for ba in emp.brand_assignments) or c.employee_id == emp.id
        )
    ]

    return {
        "status": "success",
        "employee_name": emp.name,
        "affected_dates": affected_dates,
        "newly_impacted_conflicts": [c.model_dump() for c in impacted_conflicts],
        "total_conflicts": len(roster.conflicts),
        "roster": roster.model_dump()
    }


# -----------------------------------------------------------------------------
# Views Endpoints (Company, Pod, Brand, Process, Employee)
# -----------------------------------------------------------------------------
@app.get("/api/views/company")
def get_company_view(month: str = "2026-11"):
    roster = db.get_roster(month) or scheduler.generate_monthly_roster(month)
    employees = db.list_employees()
    pods = {p.id: p.name for p in db.list_pods()}

    year, m = map(int, month.split("-"))
    num_days = calendar.monthrange(year, m)[1]
    days_meta = []
    for d in range(1, num_days + 1):
        dt = datetime(year, m, d)
        days_meta.append({
            "day": d,
            "date": dt.strftime("%Y-%m-%d"),
            "weekday": dt.strftime("%a"),
            "is_weekend": dt.weekday() in (5, 6)
        })

    grid = []
    for emp in sorted(employees, key=lambda x: (x.pod_id, not x.is_pod_lead, x.name)):
        shifts = roster.assignments.get(emp.id, {})
        emp_row = {
            "employee_id": emp.id,
            "name": emp.name,
            "pod_id": emp.pod_id,
            "pod_name": pods.get(emp.pod_id, emp.pod_id),
            "is_pod_lead": emp.is_pod_lead,
            "brands": [ba.brand_id for ba in emp.brand_assignments],
            "skills": emp.skills,
            "days": {d["date"]: shifts.get(d["date"]).model_dump() if d["date"] in shifts else None for d in days_meta},
            "summary": {
                "working": sum(1 for s in shifts.values() if s.status == ShiftStatus.WORKING),
                "weekly_off": sum(1 for s in shifts.values() if s.status == ShiftStatus.WEEKLY_OFF),
                "leave": sum(1 for s in shifts.values() if s.status in (ShiftStatus.PLANNED_LEAVE, ShiftStatus.COMP_OFF)),
                "holiday": sum(1 for s in shifts.values() if s.status == ShiftStatus.HOLIDAY_OFF),
            }
        }
        grid.append(emp_row)

    return {
        "month": month,
        "days": days_meta,
        "employees": grid
    }


@app.get("/api/views/brand/{brand_id}")
def get_brand_view(brand_id: str, month: str = "2026-11"):
    brand = db.get_brand(brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    roster = db.get_roster(month) or scheduler.generate_monthly_roster(month)
    employees = db.list_employees()
    holidays = {h.date: h for h in db.list_holidays()}

    year, m = map(int, month.split("-"))
    num_days = calendar.monthrange(year, m)[1]

    assigned_employees = [
        e for e in employees if any(ba.brand_id == brand_id for ba in e.brand_assignments)
    ]

    daily_coverage = []
    for d in range(1, num_days + 1):
        dt = datetime(year, m, d)
        date_str = dt.strftime("%Y-%m-%d")
        operating = is_brand_operating(brand, dt, holidays)

        day_info = {
            "date": date_str,
            "day": d,
            "weekday": dt.strftime("%a"),
            "operating": operating,
            "processes": {}
        }

        for proc in brand.processes:
            req = get_required_staffing(brand, proc, dt) if operating else 0
            
            # Find working employees
            active_staff = []
            for emp in employees:
                emp_day = roster.assignments.get(emp.id, {}).get(date_str)
                if emp_day and emp_day.status == ShiftStatus.WORKING:
                    covers_b = (brand_id in emp_day.brand_ids) or any(ba.brand_id == brand_id for ba in emp.brand_assignments)
                    covers_p = (proc in emp_day.processes) or any(proc in ba.processes for ba in emp.brand_assignments if ba.brand_id == brand_id) or (proc in emp.skills and emp_day.is_backup)
                    if covers_b and covers_p:
                        active_staff.append({
                            "id": emp.id,
                            "name": emp.name,
                            "is_backup": emp_day.is_backup
                        })

            day_info["processes"][proc] = {
                "required": req,
                "assigned": len(active_staff),
                "is_gap": operating and (len(active_staff) == 0),
                "is_understaffed": operating and (0 < len(active_staff) < req),
                "is_healthy": (not operating) or (len(active_staff) >= req),
                "staff": active_staff
            }

        daily_coverage.append(day_info)

    return {
        "brand": brand.model_dump(),
        "assigned_employees": [e.model_dump() for e in assigned_employees],
        "is_single_resource": len(assigned_employees) <= 1,
        "daily_coverage": daily_coverage
    }


# -----------------------------------------------------------------------------
# Export Endpoints (CSV & Excel)
# -----------------------------------------------------------------------------
@app.get("/api/export/csv")
def export_roster_csv(month: str = "2026-11"):
    roster = db.get_roster(month) or scheduler.generate_monthly_roster(month)
    employees = db.list_employees()
    year, m = map(int, month.split("-"))
    num_days = calendar.monthrange(year, m)[1]

    rows = []
    for emp in employees:
        row = {
            "Employee ID": emp.id,
            "Name": emp.name,
            "Pod": emp.pod_id,
            "Lead": "Yes" if emp.is_pod_lead else "No"
        }
        for d in range(1, num_days + 1):
            date_str = f"{year:04d}-{m:02d}-{d:02d}"
            s = roster.assignments.get(emp.id, {}).get(date_str)
            status_val = s.status.value if s else "OFF"
            if s and s.is_backup:
                status_val += " (Backup)"
            row[f"Day {d}"] = status_val
        rows.append(row)

    df = pd.DataFrame(rows)
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    stream.seek(0)

    response = Response(content=stream.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename=Roster_{month}.csv"
    return response


@app.get("/api/export/excel")
def export_roster_excel(month: str = "2026-11"):
    roster = db.get_roster(month) or scheduler.generate_monthly_roster(month)
    employees = db.list_employees()
    year, m = map(int, month.split("-"))
    num_days = calendar.monthrange(year, m)[1]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Roster {month}"

    # Header styling
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    center_align = Alignment(horizontal="center", vertical="center")

    headers = ["ID", "Employee Name", "Pod", "Role"]
    for d in range(1, num_days + 1):
        dt = datetime(year, m, d)
        headers.append(f"{d:02d}\n{dt.strftime('%a')}")
    headers.extend(["Working", "Weekly Off", "Leaves", "Holidays"])

    ws.append(headers)
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align

    # Status color fills
    fills = {
        "WORKING": PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid"),
        "WEEKLY_OFF": PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid"),
        "PLANNED_LEAVE": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "COMP_OFF": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
        "HOLIDAY_OFF": PatternFill(start_color="E0E7FF", end_color="E0E7FF", fill_type="solid")
    }

    for emp in employees:
        shifts = roster.assignments.get(emp.id, {})
        row = [emp.id, emp.name, emp.pod_id, "Pod Lead" if emp.is_pod_lead else "Specialist"]
        working_count = 0
        off_count = 0
        leave_count = 0
        holiday_count = 0

        for d in range(1, num_days + 1):
            date_str = f"{year:04d}-{m:02d}-{d:02d}"
            s = shifts.get(date_str)
            status_code = s.status.value if s else "WEEKLY_OFF"
            if status_code == "WORKING":
                code = "W (BK)" if s.is_backup else "W"
                working_count += 1
            elif status_code == "WEEKLY_OFF":
                code = "WO"
                off_count += 1
            elif status_code == "PLANNED_LEAVE":
                code = "LV"
                leave_count += 1
            elif status_code == "COMP_OFF":
                code = "CO"
                leave_count += 1
            else:
                code = "H"
                holiday_count += 1
            row.append(code)

        row.extend([working_count, off_count, leave_count, holiday_count])
        ws.append(row)

        # Style row cells
        curr_row = ws.max_row
        for col_idx in range(5, 5 + num_days):
            cell = ws.cell(row=curr_row, column=col_idx)
            val = cell.value
            if "W" in str(val):
                cell.fill = fills["WORKING"]
            elif val == "WO":
                cell.fill = fills["WEEKLY_OFF"]
            elif val == "LV":
                cell.fill = fills["PLANNED_LEAVE"]
            elif val == "CO":
                cell.fill = fills["COMP_OFF"]
            elif val == "H":
                cell.fill = fills["HOLIDAY_OFF"]
            cell.alignment = center_align

    # Auto column width
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 2, 6)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=Roster_{month}.xlsx"}
    )


# -----------------------------------------------------------------------------
# Admin & Reset
# -----------------------------------------------------------------------------
@app.post("/api/admin/reset")
def reset_database():
    db.reset_to_seed()
    scheduler.generate_monthly_roster("2026-11", auto_resolve_gaps=False)
    return {"status": "success", "message": "Database reset to initial benchmark seed data."}


# -----------------------------------------------------------------------------
# Static Files & SPA Frontend Serving
# -----------------------------------------------------------------------------
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Smart Roster Management API Running. Visit /docs for Swagger."}
