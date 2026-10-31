from typing import List, Dict
from backend.models import Pod, Brand, BrandProcessRequirement, Employee, BrandAssignment, OperatingCalendar, PublicHoliday, PlannedLeave

def get_seed_pods() -> List[Pod]:
    return [
        Pod(
            id="POD-1",
            name="Alpha Pod (Growth & D2C Essentials)",
            lead_id="EMP-004",
            description="Dedicated to high-growth lifestyle, fashion, and personal care brands"
        ),
        Pod(
            id="POD-2",
            name="Beta Pod (Omnichannel & Food/Beverage)",
            lead_id="EMP-008",
            description="Focuses on fast-moving consumables, subscriptions, and quick logistics"
        ),
        Pod(
            id="POD-3",
            name="Gamma Pod (High-Velocity Retention & Electronics)",
            lead_id="EMP-015",
            description="Handles customer escalation, tech hardware support, and retention"
        ),
        Pod(
            id="POD-4",
            name="Delta Pod (Specialty Luxury & Home)",
            lead_id="EMP-024",
            description="Premium customer experience, high-touch support, and home goods"
        ),
    ]


def get_seed_brands() -> List[Brand]:
    return [
        # --- Single-Resource Brands (Dedicated 1 Employee Handling All Processes) ---
        Brand(
            id="BRD-01",
            name="GlowSkin Care",
            pod_id="POD-1",
            operating_calendar=OperatingCalendar.DAYS_365,
            processes=["Customer Support", "Non-Delivery Reports"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
            },
            description="365-day D2C skincare brand. Needs non-stop daily CS and NDR resolution."
        ),
        Brand(
            id="BRD-03",
            name="BrewCraft Coffee",
            pod_id="POD-2",
            operating_calendar=OperatingCalendar.WEEKDAYS_AND_SAT,
            processes=["Customer Support", "Abandoned Cart Conversions"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Abandoned Cart Conversions": BrandProcessRequirement(process="Abandoned Cart Conversions", min_staffing=1, weekend_min_staffing=1),
            },
            description="Specialty coffee subscription. Operates Mon-Sat; Sundays & public holidays OFF."
        ),
        Brand(
            id="BRD-05",
            name="PureOrganics Food",
            pod_id="POD-2",
            operating_calendar=OperatingCalendar.WEEKDAYS_AND_SAT,
            processes=["Customer Support", "Non-Delivery Reports", "Abandoned Cart Conversions"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
                "Abandoned Cart Conversions": BrandProcessRequirement(process="Abandoned Cart Conversions", min_staffing=1, weekend_min_staffing=1),
            },
            description="Farm-fresh organic essentials. Mon-Sat operations."
        ),
        Brand(
            id="BRD-06",
            name="UrbanFootwear",
            pod_id="POD-1",
            operating_calendar=OperatingCalendar.NO_PUBLIC_HOLIDAYS,
            processes=["Customer Support", "Non-Delivery Reports"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
            },
            description="Trendy sneaker brand. Operates 7 days a week EXCEPT public holidays."
        ),
        Brand(
            id="BRD-07",
            name="Zest Beverage Co",
            pod_id="POD-2",
            operating_calendar=OperatingCalendar.DAYS_365,
            processes=["Customer Support", "Abandoned Cart Conversions"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Abandoned Cart Conversions": BrandProcessRequirement(process="Abandoned Cart Conversions", min_staffing=1, weekend_min_staffing=1),
            },
            description="Energy drink and sparkling seltzers. 365-day operation."
        ),
        Brand(
            id="BRD-08",
            name="Zenith Optics",
            pod_id="POD-3",
            operating_calendar=OperatingCalendar.WEEKDAYS_AND_SAT,
            processes=["Customer Support", "Retention & Loyalty"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Retention & Loyalty": BrandProcessRequirement(process="Retention & Loyalty", min_staffing=1, weekend_min_staffing=1),
            },
            description="Eyewear brand. Mon-Sat operating window."
        ),
        Brand(
            id="BRD-10",
            name="FitFuel Nutrition",
            pod_id="POD-1",
            operating_calendar=OperatingCalendar.DAYS_365,
            processes=["Customer Support", "Abandoned Cart Conversions"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Abandoned Cart Conversions": BrandProcessRequirement(process="Abandoned Cart Conversions", min_staffing=1, weekend_min_staffing=1),
            },
            description="Whey protein and dietary supplements. 365-day operation."
        ),
        Brand(
            id="BRD-11",
            name="SnackBites Quick",
            pod_id="POD-2",
            operating_calendar=OperatingCalendar.NO_PUBLIC_HOLIDAYS,
            processes=["Customer Support", "Non-Delivery Reports"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
            },
            description="Healthy snacks delivered in 45 mins. Operates daily, off on Public Holidays."
        ),
        Brand(
            id="BRD-12",
            name="Bella Cosmetics",
            pod_id="POD-4",
            operating_calendar=OperatingCalendar.WEEKDAYS_AND_SAT,
            processes=["Customer Support", "Retention & Loyalty"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Retention & Loyalty": BrandProcessRequirement(process="Retention & Loyalty", min_staffing=1, weekend_min_staffing=1),
            },
            description="Premium cosmetics & personal care. Mon-Sat coverage."
        ),
        Brand(
            id="BRD-13",
            name="CloudSleep Mattress",
            pod_id="POD-4",
            operating_calendar=OperatingCalendar.DAYS_365,
            processes=["Customer Support", "Non-Delivery Reports"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
            },
            description="Direct-to-consumer memory foam mattress brand. 365 days coverage required."
        ),

        # --- Multi-Resource Brands (2 to 3 Employees with Split or Shared Processes) ---
        Brand(
            id="BRD-02",
            name="Apex Athleisure",
            pod_id="POD-1",
            operating_calendar=OperatingCalendar.NO_PUBLIC_HOLIDAYS,
            processes=["Customer Support", "Abandoned Cart Conversions", "Non-Delivery Reports"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Abandoned Cart Conversions": BrandProcessRequirement(process="Abandoned Cart Conversions", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
            },
            description="High-volume athletic apparel brand with 3 dedicated specialists across CS, ACC, NDR."
        ),
        Brand(
            id="BRD-04",
            name="Nova Gadgets",
            pod_id="POD-3",
            operating_calendar=OperatingCalendar.DAYS_365,
            processes=["Customer Support", "Non-Delivery Reports", "Retention & Loyalty"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
                "Retention & Loyalty": BrandProcessRequirement(process="Retention & Loyalty", min_staffing=1, weekend_min_staffing=1),
            },
            description="Smart home electronics and wearables. 2 assigned specialists."
        ),
        Brand(
            id="BRD-09",
            name="LuxeHome Decor",
            pod_id="POD-4",
            operating_calendar=OperatingCalendar.WEEKDAYS_AND_SAT,
            processes=["Customer Support", "Non-Delivery Reports"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=1, weekend_min_staffing=1),
                "Non-Delivery Reports": BrandProcessRequirement(process="Non-Delivery Reports", min_staffing=1, weekend_min_staffing=1),
            },
            description="Designer furniture and lamps. Multi-resource team."
        ),
        Brand(
            id="BRD-14",
            name="Pulse Electronics",
            pod_id="POD-3",
            operating_calendar=OperatingCalendar.DAYS_365,
            processes=["Customer Support", "Abandoned Cart Conversions"],
            process_requirements={
                "Customer Support": BrandProcessRequirement(process="Customer Support", min_staffing=2, weekend_min_staffing=1),
                "Abandoned Cart Conversions": BrandProcessRequirement(process="Abandoned Cart Conversions", min_staffing=1, weekend_min_staffing=1),
            },
            description="High volume audio gear. Demands min 2 CS representatives on weekdays."
        ),
    ]


def get_seed_employees() -> List[Employee]:
    return [
        # --- POD 1 (Alpha Pod) ---
        Employee(
            id="EMP-001",
            name="Priya Sharma",
            email="priya.sharma@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports"],
            brand_assignments=[BrandAssignment(brand_id="BRD-01", processes=["Customer Support", "Non-Delivery Reports"])],
            weekly_off_days=["Sunday", "Monday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-002",
            name="Rohan Gupta",
            email="rohan.gupta@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Customer Support"],
            brand_assignments=[BrandAssignment(brand_id="BRD-02", processes=["Customer Support"])],
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-003",
            name="Ananya Iyer",
            email="ananya.iyer@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Abandoned Cart Conversions", "Retention & Loyalty"],
            brand_assignments=[BrandAssignment(brand_id="BRD-02", processes=["Abandoned Cart Conversions"])],
            weekly_off_days=["Saturday", "Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-004",
            name="Sneha Nair",
            email="sneha.nair@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=True,
            skills=["Customer Support", "Non-Delivery Reports", "Abandoned Cart Conversions"],
            brand_assignments=[],  # Pod Lead & senior escalation / floater
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-005",
            name="Karthik Rao",
            email="karthik.rao@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Non-Delivery Reports"],
            brand_assignments=[BrandAssignment(brand_id="BRD-02", processes=["Non-Delivery Reports"])],
            weekly_off_days=["Tuesday", "Wednesday"],
            preferred_off_day="Tuesday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-006",
            name="Siddharth Sen",
            email="siddharth.sen@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports"],
            brand_assignments=[BrandAssignment(brand_id="BRD-06", processes=["Customer Support", "Non-Delivery Reports"])],
            weekly_off_days=["Saturday", "Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-007",
            name="Pooja Kulkarni",
            email="pooja.kulkarni@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-10", processes=["Customer Support", "Abandoned Cart Conversions"])],
            weekly_off_days=["Wednesday", "Thursday"],
            preferred_off_day="Wednesday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-031",
            name="Aman Verma",
            email="aman.verma@datastraw.ops",
            pod_id="POD-1",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports", "Abandoned Cart Conversions"],
            brand_assignments=[],  # Pod-1 cross-brand backup specialist
            weekly_off_days=["Monday", "Tuesday"],
            preferred_off_day="Monday",
            max_weekly_days=5
        ),

        # --- POD 2 (Beta Pod) ---
        Employee(
            id="EMP-008",
            name="Vikram Malhotra",
            email="vikram.malhotra@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=True,
            skills=["Customer Support", "Abandoned Cart Conversions", "Retention & Loyalty"],
            brand_assignments=[],  # Pod Lead & floater
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-009",
            name="Aditya Joshi",
            email="aditya.joshi@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-03", processes=["Customer Support", "Abandoned Cart Conversions"])],
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-010",
            name="Meera Krishnan",
            email="meera.krishnan@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-05", processes=["Customer Support", "Non-Delivery Reports", "Abandoned Cart Conversions"])],
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-011",
            name="Kavita Sundaram",
            email="kavita.sundaram@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-07", processes=["Customer Support", "Abandoned Cart Conversions"])],
            weekly_off_days=["Monday", "Tuesday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-012",
            name="Manish Pandey",
            email="manish.pandey@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports"],
            brand_assignments=[BrandAssignment(brand_id="BRD-11", processes=["Customer Support", "Non-Delivery Reports"])],
            weekly_off_days=["Saturday", "Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-013",
            name="Tanvi Desai",
            email="tanvi.desai@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions", "Non-Delivery Reports"],
            brand_assignments=[],  # Pod 2 versatile backup
            weekly_off_days=["Friday", "Saturday"],
            preferred_off_day="Saturday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-014",
            name="Ramesh Patel",
            email="ramesh.patel@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Abandoned Cart Conversions", "Retention & Loyalty"],
            brand_assignments=[],
            weekly_off_days=["Sunday", "Monday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-032",
            name="Swati Ghosh",
            email="swati.ghosh@datastraw.ops",
            pod_id="POD-2",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports"],
            brand_assignments=[],
            weekly_off_days=["Wednesday", "Thursday"],
            preferred_off_day="Wednesday",
            max_weekly_days=5
        ),

        # --- POD 3 (Gamma Pod) ---
        Employee(
            id="EMP-015",
            name="Pooja Mehta",
            email="pooja.mehta@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=True,
            skills=["Customer Support", "Retention & Loyalty", "Non-Delivery Reports"],
            brand_assignments=[],  # Pod Lead & floater
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-016",
            name="Divya Deshmukh",
            email="divya.deshmukh@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Customer Support", "Retention & Loyalty"],
            brand_assignments=[BrandAssignment(brand_id="BRD-04", processes=["Customer Support", "Retention & Loyalty"])],
            weekly_off_days=["Thursday", "Friday"],
            preferred_off_day="Friday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-017",
            name="Varun Reddy",
            email="varun.reddy@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Non-Delivery Reports", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-04", processes=["Non-Delivery Reports"])],
            weekly_off_days=["Sunday", "Monday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-018",
            name="Amitabh Das",
            email="amitabh.das@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Customer Support", "Retention & Loyalty"],
            brand_assignments=[BrandAssignment(brand_id="BRD-08", processes=["Customer Support", "Retention & Loyalty"])],
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-019",
            name="Rajesh Khanna",
            email="rajesh.khanna@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-14", processes=["Customer Support"])],
            weekly_off_days=["Saturday", "Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-020",
            name="Farhan Ali",
            email="farhan.ali@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions"],
            brand_assignments=[BrandAssignment(brand_id="BRD-14", processes=["Customer Support", "Abandoned Cart Conversions"])],
            weekly_off_days=["Tuesday", "Wednesday"],
            preferred_off_day="Tuesday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-021",
            name="Simran Kaur",
            email="simran.kaur@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Customer Support", "Retention & Loyalty", "Abandoned Cart Conversions"],
            brand_assignments=[],  # Pod 3 Backup specialist
            weekly_off_days=["Sunday", "Monday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-022",
            name="Nikhil Bansal",
            email="nikhil.bansal@datastraw.ops",
            pod_id="POD-3",
            is_pod_lead=False,
            skills=["Non-Delivery Reports", "Customer Support"],
            brand_assignments=[],
            weekly_off_days=["Wednesday", "Thursday"],
            preferred_off_day="Wednesday",
            max_weekly_days=5
        ),

        # --- POD 4 (Delta Pod) ---
        Employee(
            id="EMP-023",
            name="Ritu Saxena",
            email="ritu.saxena@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Customer Support", "Retention & Loyalty"],
            brand_assignments=[BrandAssignment(brand_id="BRD-12", processes=["Customer Support", "Retention & Loyalty"])],
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-024",
            name="Kabir Joshi",
            email="kabir.joshi@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=True,
            skills=["Customer Support", "Non-Delivery Reports", "Retention & Loyalty"],
            brand_assignments=[],  # Pod Lead & floater
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-025",
            name="Harish Kumar",
            email="harish.kumar@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports"],
            brand_assignments=[BrandAssignment(brand_id="BRD-13", processes=["Customer Support", "Non-Delivery Reports"])],
            weekly_off_days=["Monday", "Tuesday"],
            preferred_off_day="Monday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-026",
            name="Neha Kapoor",
            email="neha.kapoor@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Customer Support"],
            brand_assignments=[BrandAssignment(brand_id="BRD-09", processes=["Customer Support"])],
            weekly_off_days=["Sunday"],
            preferred_off_day="Sunday",
            max_weekly_days=6
        ),
        Employee(
            id="EMP-027",
            name="Tarun Bhatia",
            email="tarun.bhatia@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Non-Delivery Reports", "Retention & Loyalty"],
            brand_assignments=[BrandAssignment(brand_id="BRD-09", processes=["Non-Delivery Reports"])],
            weekly_off_days=["Friday", "Saturday"],
            preferred_off_day="Saturday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-028",
            name="Kiran Mazumdar",
            email="kiran.mazumdar@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Customer Support", "Non-Delivery Reports"],
            brand_assignments=[],  # Pod 4 Backup specialist
            weekly_off_days=["Tuesday", "Wednesday"],
            preferred_off_day="Tuesday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-029",
            name="Gaurav Chawla",
            email="gaurav.chawla@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Retention & Loyalty", "Abandoned Cart Conversions"],
            brand_assignments=[],
            weekly_off_days=["Sunday", "Monday"],
            preferred_off_day="Sunday",
            max_weekly_days=5
        ),
        Employee(
            id="EMP-030",
            name="Shruti Somani",
            email="shruti.somani@datastraw.ops",
            pod_id="POD-4",
            is_pod_lead=False,
            skills=["Customer Support", "Abandoned Cart Conversions", "Non-Delivery Reports"],
            brand_assignments=[],
            weekly_off_days=["Thursday", "Friday"],
            preferred_off_day="Friday",
            max_weekly_days=5
        ),
    ]


def get_seed_public_holidays() -> List[PublicHoliday]:
    return [
        PublicHoliday(
            date="2026-11-08",
            name="Diwali Festival (Public Holiday)",
            applicable_pods=None
        ),
        PublicHoliday(
            date="2026-11-24",
            name="Guru Nanak Jayanti",
            applicable_pods=None
        ),
        PublicHoliday(
            date="2026-12-25",
            name="Christmas Day",
            applicable_pods=None
        ),
        PublicHoliday(
            date="2026-01-26",
            name="Republic Day",
            applicable_pods=None
        )
    ]


def get_seed_planned_leaves() -> List[PlannedLeave]:
    return [
        PlannedLeave(
            id="LV-001",
            employee_id="EMP-001",  # Priya Sharma (Single dedicated resource for GlowSkin Care!)
            start_date="2026-11-12",
            end_date="2026-11-14",
            leave_type="PLANNED_LEAVE",
            reason="Family wedding out of town",
            status="APPROVED"
        ),
        PlannedLeave(
            id="LV-002",
            employee_id="EMP-002",  # Rohan Gupta (Apex Athleisure CS)
            start_date="2026-11-18",
            end_date="2026-11-19",
            leave_type="PLANNED_LEAVE",
            reason="Medical appointment",
            status="APPROVED"
        ),
        PlannedLeave(
            id="LV-003",
            employee_id="EMP-025",  # Harish Kumar (Single resource for CloudSleep Mattress)
            start_date="2026-11-20",
            end_date="2026-11-21",
            leave_type="COMP_OFF",
            reason="Comp-off for festival duty overtime",
            status="APPROVED"
        ),
    ]
