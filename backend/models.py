from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class ShiftStatus(str, Enum):
    WORKING = "WORKING"
    WEEKLY_OFF = "WEEKLY_OFF"
    PLANNED_LEAVE = "PLANNED_LEAVE"
    COMP_OFF = "COMP_OFF"
    HOLIDAY_OFF = "HOLIDAY_OFF"


class OperatingCalendar(str, Enum):
    DAYS_365 = "365_DAYS"                      # 365 days including Sundays & Public Holidays
    NO_PUBLIC_HOLIDAYS = "NO_PUBLIC_HOLIDAYS"  # Daily except Public Holidays
    WEEKDAYS_AND_SAT = "WEEKDAYS_AND_SAT"      # Mon-Sat, Sun & Public Holidays OFF
    STANDARD_WEEKDAYS = "STANDARD_WEEKDAYS"    # Mon-Fri, Sat/Sun & Public Holidays OFF


class ProcessType(str, Enum):
    CS = "Customer Support"
    ACC = "Abandoned Cart Conversions"
    NDR = "Non-Delivery Reports"
    RET = "Retention & Loyalty"


class ConflictSeverity(str, Enum):
    CRITICAL = "CRITICAL"   # Complete coverage gap on required operating day
    WARNING = "WARNING"     # Understaffed or preference violation
    INFO = "INFO"           # Recommendation / notice


class Pod(BaseModel):
    id: str
    name: str
    lead_id: Optional[str] = None
    description: Optional[str] = ""


class BrandProcessRequirement(BaseModel):
    process: str
    min_staffing: int = 1
    weekend_min_staffing: Optional[int] = 1


class Brand(BaseModel):
    id: str
    name: str
    pod_id: str
    operating_calendar: OperatingCalendar
    processes: List[str]
    process_requirements: Dict[str, BrandProcessRequirement] = Field(default_factory=dict)
    description: Optional[str] = ""


class BrandAssignment(BaseModel):
    brand_id: str
    processes: List[str]   # Processes this employee handles for this brand


class Employee(BaseModel):
    id: str
    name: str
    email: str
    pod_id: str
    is_pod_lead: bool = False
    skills: List[str]  # e.g., ["Customer Support", "Abandoned Cart Conversions"]
    brand_assignments: List[BrandAssignment] = Field(default_factory=list)
    weekly_off_days: List[str] = Field(default_factory=lambda: ["Sunday"]) # e.g. ["Sunday", "Monday"]
    preferred_off_day: Optional[str] = "Sunday"
    max_weekly_days: int = 6
    active: bool = True


class PublicHoliday(BaseModel):
    date: str  # YYYY-MM-DD
    name: str
    applicable_pods: Optional[List[str]] = None  # None means all pods


class PlannedLeave(BaseModel):
    id: str
    employee_id: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    leave_type: str  # "PLANNED_LEAVE" or "COMP_OFF"
    reason: Optional[str] = ""
    status: str = "APPROVED"  # APPROVED, PENDING


class DailyAssignment(BaseModel):
    employee_id: str
    date: str  # YYYY-MM-DD
    status: ShiftStatus
    brand_ids: List[str] = Field(default_factory=list)
    processes: List[str] = Field(default_factory=list)
    is_backup: bool = False
    notes: Optional[str] = ""


class Conflict(BaseModel):
    id: str
    date: str
    severity: ConflictSeverity
    conflict_type: str  # e.g. "COVERAGE_GAP", "UNDERSTAFFED", "LEAVE_VIOLATION", "OVERWORK_VIOLATION"
    brand_id: Optional[str] = None
    brand_name: Optional[str] = None
    process: Optional[str] = None
    employee_id: Optional[str] = None
    employee_name: Optional[str] = None
    message: str
    explanation: str
    suggested_action: Optional[str] = None
    backup_recommendations: List[Dict[str, Any]] = Field(default_factory=list)


class DailyCoverageMetric(BaseModel):
    date: str
    is_operating_day: bool
    required_count: int
    assigned_count: int
    is_covered: bool
    assigned_employees: List[str] = Field(default_factory=list)


class RosterPlan(BaseModel):
    id: str
    month: str  # "YYYY-MM"
    title: str
    status: str = "DRAFT"  # DRAFT, PUBLISHED
    assignments: Dict[str, Dict[str, DailyAssignment]] = Field(default_factory=dict)
    # employee_id -> { date_str: DailyAssignment }
    conflicts: List[Conflict] = Field(default_factory=list)
    created_at: str
    updated_at: str


class LeaveSimulationRequest(BaseModel):
    employee_id: str
    start_date: str
    end_date: str
    leave_type: str = "PLANNED_LEAVE"
    reason: str = "Emergency Leave"


class ManualShiftUpdateRequest(BaseModel):
    employee_id: str
    date: str
    status: ShiftStatus
    brand_ids: Optional[List[str]] = None
    processes: Optional[List[str]] = None
    notes: Optional[str] = None


class QuickRebalanceRequest(BaseModel):
    month: str
    conflict_id: Optional[str] = None
    auto_resolve_all: bool = False
