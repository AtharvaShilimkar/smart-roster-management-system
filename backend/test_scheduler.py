import pytest
from backend.database import db
from backend.scheduler import scheduler
from backend.validator import validate_roster
from backend.models import ShiftStatus, ManualShiftUpdateRequest


def test_seed_data_requirements():
    db.reset_to_seed()
    employees = db.list_employees()
    brands = db.list_brands()
    pods = db.list_pods()

    # Requirement: At least 30 employees
    assert len(employees) >= 30, f"Expected >= 30 employees, got {len(employees)}"

    # Requirement: Multiple operational pods with Pod Leads
    assert len(pods) >= 4
    for pod in pods:
        assert pod.lead_id is not None, f"Pod {pod.id} must have a lead"

    # Requirement: ~80% single-resource brands
    single_res_brands = 0
    multi_res_brands = 0
    for b in brands:
        assigned_emps = [e for e in employees if any(ba.brand_id == b.id for ba in e.brand_assignments)]
        if len(assigned_emps) <= 1:
            single_res_brands += 1
        else:
            multi_res_brands += 1

    ratio = single_res_brands / len(brands)
    assert ratio >= 0.7, f"Expected ~80% single resource brands, got {ratio:.2f}"
    assert multi_res_brands >= 2, "Expected multiple multi-resource brands"


def test_monthly_roster_generation():
    db.reset_to_seed()
    plan = scheduler.generate_monthly_roster("2026-11", auto_resolve_gaps=False)

    assert plan is not None
    assert plan.month == "2026-11"
    assert len(plan.assignments) >= 30

    # Check Priya Sharma (EMP-001) has planned leave Nov 12-14
    priya_nov12 = plan.assignments["EMP-001"]["2026-11-12"]
    assert priya_nov12.status == ShiftStatus.PLANNED_LEAVE

    # Check conflicts detected
    assert len(plan.conflicts) > 0
    # There should be coverage gap conflicts for GlowSkin Care during Priya's leaves or weekly offs
    glowskin_conflicts = [c for c in plan.conflicts if c.brand_id == "BRD-01"]
    assert len(glowskin_conflicts) > 0, "GlowSkin Care (365 days, 1 employee) must flag coverage gaps on off days"


def test_smart_auto_rebalance():
    db.reset_to_seed()
    raw_plan = scheduler.generate_monthly_roster("2026-11", auto_resolve_gaps=False)
    initial_critical_gaps = len([c for c in raw_plan.conflicts if c.severity == "CRITICAL"])

    rebalanced_plan = scheduler.generate_monthly_roster("2026-11", auto_resolve_gaps=True)
    rebalanced_critical_gaps = len([c for c in rebalanced_plan.conflicts if c.severity == "CRITICAL"])

    # Auto-rebalancing should resolve available coverage gaps using qualified floaters
    assert rebalanced_critical_gaps < initial_critical_gaps, (
        f"Rebalanced critical gaps ({rebalanced_critical_gaps}) should be less than initial ({initial_critical_gaps})"
    )
