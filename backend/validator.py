from datetime import datetime, timedelta
import calendar
from typing import List, Dict, Tuple, Any, Optional
from backend.models import (
    RosterPlan, Conflict, ConflictSeverity, ShiftStatus, OperatingCalendar,
    Brand, Employee, PublicHoliday, PlannedLeave, DailyAssignment
)
from backend.database import db


def is_brand_operating(brand: Brand, dt: datetime, holidays: Dict[str, PublicHoliday]) -> bool:
    date_str = dt.strftime("%Y-%m-%d")
    weekday_idx = dt.weekday()  # 0=Mon, ..., 6=Sun
    is_sunday = (weekday_idx == 6)
    is_saturday = (weekday_idx == 5)
    is_holiday = date_str in holidays

    cal = brand.operating_calendar
    if cal == OperatingCalendar.DAYS_365:
        return True
    elif cal == OperatingCalendar.NO_PUBLIC_HOLIDAYS:
        return not is_holiday
    elif cal == OperatingCalendar.WEEKDAYS_AND_SAT:
        return (not is_sunday) and (not is_holiday)
    elif cal == OperatingCalendar.STANDARD_WEEKDAYS:
        return (not is_saturday) and (not is_sunday) and (not is_holiday)
    return True


def get_required_staffing(brand: Brand, process: str, dt: datetime) -> int:
    req = brand.process_requirements.get(process)
    if not req:
        return 1
    weekday_idx = dt.weekday()
    is_weekend = (weekday_idx in (5, 6))
    if is_weekend and req.weekend_min_staffing is not None:
        return req.weekend_min_staffing
    return req.min_staffing


def find_backup_candidates(
    date_str: str,
    target_brand: Brand,
    target_process: str,
    exclude_emp_ids: List[str],
    current_assignments: Dict[str, Dict[str, DailyAssignment]]
) -> List[Dict[str, Any]]:
    """
    Finds and ranks viable backup candidates for a given brand and process on date_str.
    Criteria:
    1. Must possess the target_process skill.
    2. Not currently on approved leave on date_str.
    3. Same Pod gives preference (+15 pts).
    4. Floater / unassigned to full-time brand gives preference (+10 pts).
    5. Currently WEEKLY_OFF or COMP_OFF or not yet loaded with critical brands on that day.
    """
    candidates = []
    employees = db.list_employees()
    dt = datetime.strptime(date_str, "%Y-%m-%d")

    for emp in employees:
        if emp.id in exclude_emp_ids or not emp.active:
            continue

        # Check skill qualification
        if target_process not in emp.skills:
            continue

        emp_day = current_assignments.get(emp.id, {}).get(date_str)
        emp_status = emp_day.status if emp_day else ShiftStatus.WEEKLY_OFF

        # Cannot backup if on approved leave
        if emp_status == ShiftStatus.PLANNED_LEAVE:
            continue

        score = 0
        reasons = []

        # 1. Pod affinity
        if emp.pod_id == target_brand.pod_id:
            score += 15
            reasons.append(f"Same Pod ({emp.pod_id})")
        else:
            score += 5
            reasons.append("Cross-Pod Backup")

        # 2. Availability status on this date
        if emp_status == ShiftStatus.WEEKLY_OFF:
            score += 12
            reasons.append("Currently on Weekly Off (Can swap or comp-off)")
        elif emp_status == ShiftStatus.WORKING:
            # Check how many brands they are already covering today
            assigned_brands = emp_day.brand_ids if emp_day else []
            if len(assigned_brands) == 0:
                score += 20
                reasons.append("On Shift & Available (No primary brand active today)")
            elif len(assigned_brands) == 1:
                score += 5
                reasons.append(f"Already covering {assigned_brands[0]} (Partial overlap)")
            else:
                score -= 10
                reasons.append("Heavily loaded with multiple brands")

        # 3. Dedicated vs floater
        if len(emp.brand_assignments) == 0:
            score += 10
            reasons.append("Designated Floater / Backup Specialist")

        candidates.append({
            "employee_id": emp.id,
            "employee_name": emp.name,
            "pod_id": emp.pod_id,
            "current_status": emp_status.value if hasattr(emp_status, "value") else str(emp_status),
            "suitability_score": score,
            "match_reasons": ", ".join(reasons)
        })

    candidates.sort(key=lambda x: x["suitability_score"], reverse=True)
    return candidates[:5]


def validate_roster(
    roster_assignments: Dict[str, Dict[str, DailyAssignment]],
    year: int,
    month: int
) -> List[Conflict]:
    """
    Validates a complete monthly roster across:
    1. Operational coverage requirements per brand and process.
    2. Employee-level constraints (Leaves, Overwork > 6 consecutive days, Overlaps).
    """
    conflicts: List[Conflict] = []
    brands = db.list_brands()
    employees = db.list_employees()
    emp_map = {e.id: e for e in employees}
    holidays = {h.date: h for h in db.list_holidays()}
    leaves = db.list_leaves()

    # Pre-map leaves for fast lookup: (emp_id, date_str) -> PlannedLeave
    leave_lookup: Dict[Tuple[str, str], PlannedLeave] = {}
    for lv in leaves:
        if lv.status != "APPROVED":
            continue
        try:
            start_dt = datetime.strptime(lv.start_date, "%Y-%m-%d")
            end_dt = datetime.strptime(lv.end_date, "%Y-%m-%d")
            curr = start_dt
            while curr <= end_dt:
                leave_lookup[(lv.employee_id, curr.strftime("%Y-%m-%d"))] = lv
                curr += timedelta(days=1)
        except Exception:
            pass

    num_days = calendar.monthrange(year, month)[1]
    conflict_counter = 1

    # -------------------------------------------------------------
    # 1. Operational Coverage Validation (Brand & Process level)
    # -------------------------------------------------------------
    for day in range(1, num_days + 1):
        dt = datetime(year, month, day)
        date_str = dt.strftime("%Y-%m-%d")
        day_name = dt.strftime("%A")

        for brand in brands:
            is_operating = is_brand_operating(brand, dt, holidays)
            if not is_operating:
                continue

            for proc in brand.processes:
                req_count = get_required_staffing(brand, proc, dt)
                assigned_working_emps = []

                # Find all employees scheduled WORKING that cover this brand and process
                for emp in employees:
                    emp_day = roster_assignments.get(emp.id, {}).get(date_str)
                    if not emp_day:
                        continue
                    if emp_day.status == ShiftStatus.WORKING:
                        # Check if assigned to this brand and process
                        covers_brand = (brand.id in emp_day.brand_ids) or any(ba.brand_id == brand.id for ba in emp.brand_assignments)
                        covers_proc = (proc in emp_day.processes) or any(
                            proc in ba.processes for ba in emp.brand_assignments if ba.brand_id == brand.id
                        ) or (proc in emp.skills and emp_day.is_backup)

                        if covers_brand and covers_proc:
                            assigned_working_emps.append(emp.id)

                actual_count = len(assigned_working_emps)

                # Detection of GAP or UNDERSTAFFING
                if actual_count < req_count:
                    backup_recs = find_backup_candidates(
                        date_str=date_str,
                        target_brand=brand,
                        target_process=proc,
                        exclude_emp_ids=assigned_working_emps,
                        current_assignments=roster_assignments
                    )

                    if actual_count == 0:
                        is_single_resource = len([
                            e for e in employees if any(ba.brand_id == brand.id for ba in e.brand_assignments)
                        ]) <= 1
                        
                        arch_note = " (Single Dedicated Resource Brand)" if is_single_resource else ""
                        msg = f"Zero coverage for {brand.name} [{proc}] on {day_name}, {date_str}{arch_note}."
                        explanation = (
                            f"{brand.name} operates on {day_name} under policy '{brand.operating_calendar.value}', "
                            f"requiring at least {req_count} staff on {proc}. "
                            f"Currently 0 active staff scheduled."
                        )
                        action = f"Assign an available pod floater or swap off-day with backup candidate."

                        conflicts.append(Conflict(
                            id=f"CONF-{conflict_counter:04d}",
                            date=date_str,
                            severity=ConflictSeverity.CRITICAL,
                            conflict_type="COVERAGE_GAP",
                            brand_id=brand.id,
                            brand_name=brand.name,
                            process=proc,
                            message=msg,
                            explanation=explanation,
                            suggested_action=action,
                            backup_recommendations=backup_recs
                        ))
                        conflict_counter += 1
                    else:
                        msg = f"Understaffed: {brand.name} [{proc}] on {day_name}, {date_str} ({actual_count}/{req_count} present)."
                        explanation = (
                            f"Minimum required coverage is {req_count}, but only {actual_count} staff member ({assigned_working_emps[0]}) is working."
                        )
                        action = f"Allocate a secondary team member from {brand.pod_id} to satisfy peak coverage."

                        conflicts.append(Conflict(
                            id=f"CONF-{conflict_counter:04d}",
                            date=date_str,
                            severity=ConflictSeverity.WARNING,
                            conflict_type="UNDERSTAFFED",
                            brand_id=brand.id,
                            brand_name=brand.name,
                            process=proc,
                            message=msg,
                            explanation=explanation,
                            suggested_action=action,
                            backup_recommendations=backup_recs
                        ))
                        conflict_counter += 1

    # -------------------------------------------------------------
    # 2. Employee Constraints & Health Validation
    # -------------------------------------------------------------
    for emp in employees:
        emp_assignments = roster_assignments.get(emp.id, {})
        consecutive_work_days = 0

        for day in range(1, num_days + 1):
            dt = datetime(year, month, day)
            date_str = dt.strftime("%Y-%m-%d")
            emp_day = emp_assignments.get(date_str)
            status = emp_day.status if emp_day else ShiftStatus.WEEKLY_OFF

            # Check 1: Working on an approved leave day
            if (emp.id, date_str) in leave_lookup and status == ShiftStatus.WORKING:
                lv = leave_lookup[(emp.id, date_str)]
                conflicts.append(Conflict(
                    id=f"CONF-{conflict_counter:04d}",
                    date=date_str,
                    severity=ConflictSeverity.CRITICAL,
                    conflict_type="LEAVE_VIOLATION",
                    employee_id=emp.id,
                    employee_name=emp.name,
                    message=f"{emp.name} is scheduled to work during approved leave ({lv.reason}).",
                    explanation=f"Employee has approved {lv.leave_type} from {lv.start_date} to {lv.end_date}. Scheduling 'WORKING' violates statutory leave policy.",
                    suggested_action=f"Switch status to {lv.leave_type} and assign backup coverage.",
                    backup_recommendations=[]
                ))
                conflict_counter += 1

            # Check 2: Overwork / fatigue (consecutive working days > 6)
            if status == ShiftStatus.WORKING:
                consecutive_work_days += 1
                if consecutive_work_days > 6:
                    conflicts.append(Conflict(
                        id=f"CONF-{conflict_counter:04d}",
                        date=date_str,
                        severity=ConflictSeverity.WARNING,
                        conflict_type="OVERWORK_VIOLATION",
                        employee_id=emp.id,
                        employee_name=emp.name,
                        message=f"{emp.name} scheduled for {consecutive_work_days} consecutive days without a rest day.",
                        explanation=f"Exceeds fair labor and fatigue safety policy (max 6 consecutive days).",
                        suggested_action=f"Schedule a weekly off or comp-off on or before {date_str}.",
                        backup_recommendations=[]
                    ))
                    conflict_counter += 1
            else:
                consecutive_work_days = 0

    return conflicts
