import calendar
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from backend.models import (
    RosterPlan, ShiftStatus, DailyAssignment, Brand, Employee,
    PublicHoliday, PlannedLeave, OperatingCalendar
)
from backend.database import db
from backend.validator import validate_roster, is_brand_operating, get_required_staffing


class RosterScheduler:
    def __init__(self):
        pass

    def generate_monthly_roster(self, month_str: str, auto_resolve_gaps: bool = False) -> RosterPlan:
        """
        Generates a complete monthly roster for all employees and brands.
        month_str format: "YYYY-MM", e.g. "2026-11"
        """
        year, month = map(int, month_str.split("-"))
        num_days = calendar.monthrange(year, month)[1]

        employees = db.list_employees()
        brands = db.list_brands()
        brand_map = {b.id: b for b in brands}
        holidays = {h.date: h for h in db.list_holidays()}
        leaves = db.list_leaves()

        # Build leaves lookup: (emp_id, date_str) -> PlannedLeave
        leave_lookup: Dict[tuple, PlannedLeave] = {}
        for lv in leaves:
            if lv.status != "APPROVED":
                continue
            try:
                s_dt = datetime.strptime(lv.start_date, "%Y-%m-%d")
                e_dt = datetime.strptime(lv.end_date, "%Y-%m-%d")
                curr = s_dt
                while curr <= e_dt:
                    leave_lookup[(lv.employee_id, curr.strftime("%Y-%m-%d"))] = lv
                    curr += timedelta(days=1)
            except Exception:
                pass

        # assignments: employee_id -> { date_str: DailyAssignment }
        assignments: Dict[str, Dict[str, DailyAssignment]] = {e.id: {} for e in employees}

        # ---------------------------------------------------------------------
        # Phase 1: Baseline Employee Schedule Generation
        # ---------------------------------------------------------------------
        for emp in employees:
            assigned_brand_objs = [brand_map[ba.brand_id] for ba in emp.brand_assignments if ba.brand_id in brand_map]

            for day in range(1, num_days + 1):
                dt = datetime(year, month, day)
                date_str = dt.strftime("%Y-%m-%d")
                day_name = dt.strftime("%A")

                # 1. Check Approved Planned Leave / Comp-Off
                if (emp.id, date_str) in leave_lookup:
                    lv = leave_lookup[(emp.id, date_str)]
                    status = ShiftStatus.PLANNED_LEAVE if lv.leave_type == "PLANNED_LEAVE" else ShiftStatus.COMP_OFF
                    assignments[emp.id][date_str] = DailyAssignment(
                        employee_id=emp.id,
                        date=date_str,
                        status=status,
                        brand_ids=[],
                        processes=[],
                        is_backup=False,
                        notes=f"Approved leave: {lv.reason}"
                    )
                    continue

                # 2. Check Public Holiday
                is_holiday = date_str in holidays
                # If brand operates 365 days, employee may work on public holiday (unless it's weekly off)
                brand_demands_holiday_work = any(b.operating_calendar == OperatingCalendar.DAYS_365 for b in assigned_brand_objs)

                if is_holiday and not brand_demands_holiday_work:
                    assignments[emp.id][date_str] = DailyAssignment(
                        employee_id=emp.id,
                        date=date_str,
                        status=ShiftStatus.HOLIDAY_OFF,
                        brand_ids=[],
                        processes=[],
                        is_backup=False,
                        notes=f"Public Holiday: {holidays[date_str].name}"
                    )
                    continue

                # 3. Check Configured Weekly Off
                if day_name in emp.weekly_off_days:
                    assignments[emp.id][date_str] = DailyAssignment(
                        employee_id=emp.id,
                        date=date_str,
                        status=ShiftStatus.WEEKLY_OFF,
                        brand_ids=[],
                        processes=[],
                        is_backup=False,
                        notes="Scheduled Weekly Off"
                    )
                    continue

                # 4. Standard Working Shift
                # Collect active brands and processes for this employee on this day
                active_brands = []
                active_processes = []
                for ba in emp.brand_assignments:
                    b_obj = brand_map.get(ba.brand_id)
                    if b_obj and is_brand_operating(b_obj, dt, holidays):
                        active_brands.append(ba.brand_id)
                        active_processes.extend(ba.processes)

                # For floaters / pod leads with no fixed brands
                if not active_brands and emp.skills:
                    active_processes = list(set(emp.skills))

                assignments[emp.id][date_str] = DailyAssignment(
                    employee_id=emp.id,
                    date=date_str,
                    status=ShiftStatus.WORKING,
                    brand_ids=list(set(active_brands)),
                    processes=list(set(active_processes)),
                    is_backup=False,
                    notes="Standard Working Shift"
                )

        # ---------------------------------------------------------------------
        # Phase 2: Optional Smart Auto-Resolver / Backup Allocation
        # ---------------------------------------------------------------------
        if auto_resolve_gaps:
            self._auto_resolve_coverage_gaps(assignments, year, month, employees, brands, holidays)

        # ---------------------------------------------------------------------
        # Phase 3: Conflict Validation & Audit Generation
        # ---------------------------------------------------------------------
        conflicts = validate_roster(assignments, year, month)

        now_str = datetime.now().isoformat()
        plan = RosterPlan(
            id=f"ROSTER-{month_str}",
            month=month_str,
            title=f"Monthly Roster - {datetime(year, month, 1).strftime('%B %Y')}",
            status="DRAFT",
            assignments=assignments,
            conflicts=conflicts,
            created_at=now_str,
            updated_at=now_str
        )

        db.save_roster(plan)
        return plan

    def _auto_resolve_coverage_gaps(
        self,
        assignments: Dict[str, Dict[str, DailyAssignment]],
        year: int,
        month: int,
        employees: List[Employee],
        brands: List[Brand],
        holidays: Dict[str, PublicHoliday]
    ):
        """
        Intelligently resolves coverage gaps by finding suitable floaters or off-duty
        pod teammates and scheduling them as backups with rotational comp-off balance.
        """
        num_days = calendar.monthrange(year, month)[1]

        for day in range(1, num_days + 1):
            dt = datetime(year, month, day)
            date_str = dt.strftime("%Y-%m-%d")

            for brand in brands:
                if not is_brand_operating(brand, dt, holidays):
                    continue

                for proc in brand.processes:
                    req_count = get_required_staffing(brand, proc, dt)
                    
                    # Count currently assigned working employees for this brand & proc
                    current_workers = [
                        emp.id for emp in employees
                        if assignments[emp.id][date_str].status == ShiftStatus.WORKING
                        and (
                            brand.id in assignments[emp.id][date_str].brand_ids
                            or any(ba.brand_id == brand.id for ba in emp.brand_assignments)
                        )
                        and (
                            proc in assignments[emp.id][date_str].processes
                            or any(proc in ba.processes for ba in emp.brand_assignments if ba.brand_id == brand.id)
                            or (proc in emp.skills and assignments[emp.id][date_str].is_backup)
                        )
                    ]

                    needed = req_count - len(current_workers)
                    if needed <= 0:
                        continue

                    # Search for suitable backups (prefer same pod floaters, then cross-pod floaters)
                    candidates = []
                    for cand in employees:
                        if cand.id in current_workers:
                            continue
                        if proc not in cand.skills:
                            continue
                        cand_day = assignments[cand.id][date_str]
                        if cand_day.status == ShiftStatus.PLANNED_LEAVE:
                            continue

                        # Compute suitability
                        score = 0
                        if cand.pod_id == brand.pod_id:
                            score += 20
                        if len(cand.brand_assignments) == 0:
                            score += 15  # Dedicated floater
                        if cand_day.status == ShiftStatus.WORKING and len(cand_day.brand_ids) == 0:
                            score += 25  # Working with open capacity

                        candidates.append((score, cand))

                    candidates.sort(key=lambda x: x[0], reverse=True)

                    for _, cand in candidates[:needed]:
                        cand_day = assignments[cand.id][date_str]
                        cand_day.status = ShiftStatus.WORKING
                        cand_day.is_backup = True
                        if brand.id not in cand_day.brand_ids:
                            cand_day.brand_ids.append(brand.id)
                        if proc not in cand_day.processes:
                            cand_day.processes.append(proc)
                        cand_day.notes = f"Auto-allocated backup for {brand.name} [{proc}]"


scheduler = RosterScheduler()
