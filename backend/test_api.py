from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_index_page():
    res = client.get("/")
    assert res.status_code == 200
    assert "Smart Roster System" in res.text

def test_bootstrap():
    res = client.get("/api/bootstrap?month=2026-11")
    assert res.status_code == 200
    data = res.json()
    assert "kpis" in data
    assert data["kpis"]["total_employees"] >= 30
    assert len(data["brands"]) >= 10
    assert len(data["pods"]) >= 4

def test_views():
    res_comp = client.get("/api/views/company?month=2026-11")
    assert res_comp.status_code == 200
    assert len(res_comp.json()["employees"]) >= 30

    res_brand = client.get("/api/views/brand/BRD-01?month=2026-11")
    assert res_brand.status_code == 200
    assert res_brand.json()["brand"]["id"] == "BRD-01"

def test_shift_update_and_revalidation():
    # Update EMP-001 (Priya Sharma) on 2026-11-03 to WORKING
    payload = {
        "employee_id": "EMP-001",
        "date": "2026-11-03",
        "status": "WORKING",
        "notes": "Testing shift update"
    }
    res = client.post("/api/roster/shift/update", json=payload)
    assert res.status_code == 200
    assert res.json()["status"] == "success"

def test_csv_export():
    res = client.get("/api/export/csv?month=2026-11")
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "Priya Sharma" in res.text

def test_excel_export():
    res = client.get("/api/export/excel?month=2026-11")
    assert res.status_code == 200
    assert "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" in res.headers["content-type"]
