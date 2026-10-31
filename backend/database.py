import json
import os
from typing import Dict, List, Optional
from backend.models import (
    Pod, Brand, Employee, PublicHoliday, PlannedLeave, RosterPlan, ShiftStatus, DailyAssignment
)
from backend.seed_data import (
    get_seed_pods, get_seed_brands, get_seed_employees,
    get_seed_public_holidays, get_seed_planned_leaves
)

DB_FILE = os.path.join(os.path.dirname(__file__), "app_data.json")


class DataStore:
    def __init__(self):
        self.pods: Dict[str, Pod] = {}
        self.brands: Dict[str, Brand] = {}
        self.employees: Dict[str, Employee] = {}
        self.public_holidays: Dict[str, PublicHoliday] = {}
        self.planned_leaves: Dict[str, PlannedLeave] = {}
        self.rosters: Dict[str, RosterPlan] = {}  # month -> RosterPlan
        self.load_or_seed()

    def reset_to_seed(self):
        self.pods = {p.id: p for p in get_seed_pods()}
        self.brands = {b.id: b for b in get_seed_brands()}
        self.employees = {e.id: e for e in get_seed_employees()}
        self.public_holidays = {h.date: h for h in get_seed_public_holidays()}
        self.planned_leaves = {l.id: l for l in get_seed_planned_leaves()}
        self.rosters = {}
        self.save()

    def load_or_seed(self):
        if not os.path.exists(DB_FILE):
            self.reset_to_seed()
            return

        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.pods = {p["id"]: Pod(**p) for p in data.get("pods", [])}
            self.brands = {b["id"]: Brand(**b) for b in data.get("brands", [])}
            self.employees = {e["id"]: Employee(**e) for e in data.get("employees", [])}
            self.public_holidays = {h["date"]: PublicHoliday(**h) for h in data.get("public_holidays", [])}
            self.planned_leaves = {l["id"]: PlannedLeave(**l) for l in data.get("planned_leaves", [])}
            self.rosters = {r["month"]: RosterPlan(**r) for r in data.get("rosters", [])}

            if not self.employees or not self.brands:
                self.reset_to_seed()
        except Exception as ex:
            print(f"[Warning] Failed to load data from {DB_FILE}: {ex}. Re-seeding database.")
            self.reset_to_seed()

    def save(self):
        try:
            data = {
                "pods": [p.model_dump() for p in self.pods.values()],
                "brands": [b.model_dump() for b in self.brands.values()],
                "employees": [e.model_dump() for e in self.employees.values()],
                "public_holidays": [h.model_dump() for h in self.public_holidays.values()],
                "planned_leaves": [l.model_dump() for l in self.planned_leaves.values()],
                "rosters": [r.model_dump() for r in self.rosters.values()]
            }
            with open(DB_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as ex:
            print(f"[Error] Failed to save database: {ex}")

    # --- Pods ---
    def list_pods(self) -> List[Pod]:
        return list(self.pods.values())

    def get_pod(self, pod_id: str) -> Optional[Pod]:
        return self.pods.get(pod_id)

    # --- Brands ---
    def list_brands(self) -> List[Brand]:
        return list(self.brands.values())

    def get_brand(self, brand_id: str) -> Optional[Brand]:
        return self.brands.get(brand_id)

    def save_brand(self, brand: Brand):
        self.brands[brand.id] = brand
        self.save()

    # --- Employees ---
    def list_employees(self) -> List[Employee]:
        return list(self.employees.values())

    def get_employee(self, emp_id: str) -> Optional[Employee]:
        return self.employees.get(emp_id)

    def save_employee(self, emp: Employee):
        self.employees[emp.id] = emp
        self.save()

    def delete_employee(self, emp_id: str):
        if emp_id in self.employees:
            del self.employees[emp_id]
            self.save()

    # --- Public Holidays ---
    def list_holidays(self) -> List[PublicHoliday]:
        return sorted(list(self.public_holidays.values()), key=lambda x: x.date)

    def add_holiday(self, holiday: PublicHoliday):
        self.public_holidays[holiday.date] = holiday
        self.save()

    # --- Planned Leaves ---
    def list_leaves(self) -> List[PlannedLeave]:
        return sorted(list(self.planned_leaves.values()), key=lambda x: x.start_date)

    def add_leave(self, leave: PlannedLeave):
        self.planned_leaves[leave.id] = leave
        self.save()

    def delete_leave(self, leave_id: str):
        if leave_id in self.planned_leaves:
            del self.planned_leaves[leave_id]
            self.save()

    # --- Rosters ---
    def get_roster(self, month: str) -> Optional[RosterPlan]:
        return self.rosters.get(month)

    def save_roster(self, roster: RosterPlan):
        self.rosters[roster.month] = roster
        self.save()


db = DataStore()
