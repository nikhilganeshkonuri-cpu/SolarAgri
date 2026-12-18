import asyncio
import httpx

from app.core.database import Base, SessionLocal, engine
from app.main import app
from app.services.simulator import seed_initial_data


def _setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()


async def _run_api_checks():
    _setup_db()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        res = await client.get("/api/v1/dashboard/summary")
        assert res.status_code == 200
        data = res.json()
        assert data["project_name"] == "SOLAR FARM AI"
        assert data["simulation_mode"] is True
        assert data["kpis"]["total_farm_area_ha"] > 0

        for gran in ["daily", "weekly", "monthly"]:
            r = await client.get(f"/api/v1/dashboard/analytics?granularity={gran}")
            assert r.status_code == 200
            assert len(r.json()) > 0

        res = await client.get("/api/v1/agrivoltaics/overview")
        assert res.status_code == 200
        overview = res.json()
        assert len(overview["arrays"]) >= 4
        arr_id = overview["arrays"][0]["id"]

        patch_res = await client.patch(
            f"/api/v1/agrivoltaics/arrays/{arr_id}/tilt",
            json={"tilt_angle_deg": 32.0, "shade_mode": "Canopy Cooling"},
        )
        assert patch_res.status_code == 200
        assert patch_res.json()["tilt_angle_deg"] == 32.0

        res = await client.get("/api/v1/robots/")
        assert res.status_code == 200
        robots = res.json()["robots"]
        assert len(robots) == 4

        cmd_res = await client.post(
            f"/api/v1/robots/{robots[0]['id']}/command",
            json={
                "action": "start_seeding",
                "zone_id": 1,
                "crop_seed": "Tomato",
                "seed_quantity_kg": 10,
                "plant_spacing_cm": 35,
            },
        )
        assert cmd_res.status_code == 200
        assert cmd_res.json()["is_simulated"] is True

        weed_res = await client.post("/api/v1/robots/vision/analyze-sample/weed")
        assert weed_res.status_code == 200
        assert weed_res.json()["mode"] == "weed_detection"
        assert len(weed_res.json()["annotated_image_base64"]) > 100

        disease_res = await client.post("/api/v1/robots/vision/analyze-sample/disease")
        assert disease_res.status_code == 200
        assert disease_res.json()["mode"] == "disease_scouting"
        assert "not a guaranteed" in disease_res.json()["disclaimer"].lower()

        payload = {
            "advisory_input": {
                "crop_name": "Tomato",
                "soil_type": "Loamy",
                "soil_moisture": 34.0,
                "temperature": 28.5,
                "humidity": 62.0,
                "ph_value": 6.4,
                "location": "Semi-Arid Farm",
                "season": "Summer",
                "available_water": 4000.0,
            },
            "question": "Should I irrigate today and how much fertilizer does tomato need?",
        }
        chat_res = await client.post("/api/v1/advisory/chat", json=payload)
        assert chat_res.status_code == 200
        body = chat_res.json()
        assert len(body["answer"]) > 40
        assert body["structured_report"]["suitability_score"] > 0

        ingest_res = await client.post(
            "/api/v1/sensors/ingest",
            json={
                "node_id": "ESP32-TEST-09",
                "zone_id": 1,
                "soil_moisture_pct": 27.5,
                "soil_temp_c": 23.0,
                "ambient_temp_c": 29.0,
                "humidity_pct": 54.0,
                "soil_ph": 6.5,
                "solar_irradiance_wm2": 840.0,
                "is_simulated": True,
            },
        )
        assert ingest_res.status_code == 200
        assert ingest_res.json()["node_id"] == "ESP32-TEST-09"

        csv_res = await client.get("/api/v1/sensors/reports/export?format=csv")
        assert csv_res.status_code == 200
        assert "Solar_Generated_kWh" in csv_res.text


def test_full_backend_api():
    asyncio.run(_run_api_checks())
