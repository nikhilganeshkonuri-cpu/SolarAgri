import csv
import io
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.iot.mqtt_service import mqtt_bridge
from app.models.farm import (
    BatteryBank,
    EnergyLog,
    FarmAlert,
    FarmZone,
    RobotUnit,
    SensorNode,
    SensorReading,
    SolarArray,
)
from app.schemas.farm import ESP32TelemetryIn, SensorNodeOut, SensorReadingOut

router = APIRouter(prefix="/sensors", tags=["IoT Sensors & Reports"])


@router.get("/nodes", response_model=list[SensorNodeOut])
def list_sensor_nodes(db: Session = Depends(get_db)):
    return db.scalars(select(SensorNode).order_by(SensorNode.id.asc())).all()


@router.get("/readings", response_model=list[SensorReadingOut])
def list_sensor_readings(
    zone_id: int | None = Query(default=None),
    limit: int = Query(default=40, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(SensorReading).order_by(SensorReading.recorded_at.desc())
    if zone_id is not None:
        stmt = stmt.where(SensorReading.zone_id == zone_id)
    return db.scalars(stmt.limit(limit)).all()


@router.post("/ingest", response_model=SensorReadingOut)
def ingest_esp32_telemetry(payload: ESP32TelemetryIn, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    node = db.scalar(select(SensorNode).where(SensorNode.node_id == payload.node_id))
    if not node:
        node = SensorNode(
            node_id=payload.node_id,
            name=f"ESP32 Field Node {payload.node_id}",
            zone_id=payload.zone_id,
            protocol="HTTP/ESP32" if not payload.is_simulated else "MQTT/ESP32-Sim",
            mqtt_topic=f"solarfarm/sensors/{payload.node_id}/telemetry",
            status="Online (Hardware)" if not payload.is_simulated else "Online (Simulated)",
            is_simulated=payload.is_simulated,
            last_seen=now,
        )
        db.add(node)
    else:
        node.last_seen = now
        node.is_simulated = payload.is_simulated
        node.status = "Online (Hardware)" if not payload.is_simulated else "Online (Simulated)"

    reading = SensorReading(
        node_id=payload.node_id,
        zone_id=payload.zone_id,
        soil_moisture_pct=payload.soil_moisture_pct,
        soil_temp_c=payload.soil_temp_c,
        ambient_temp_c=payload.ambient_temp_c,
        humidity_pct=payload.humidity_pct,
        soil_ph=payload.soil_ph,
        solar_irradiance_wm2=payload.solar_irradiance_wm2,
        water_flow_lpm=payload.water_flow_lpm,
        rain_mm=payload.rain_mm,
        ec_ms_cm=payload.ec_ms_cm,
        nitrogen_ppm=payload.nitrogen_ppm,
        phosphorus_ppm=payload.phosphorus_ppm,
        potassium_ppm=payload.potassium_ppm,
        is_simulated=payload.is_simulated,
        recorded_at=now,
    )
    db.add(reading)

    if payload.soil_moisture_pct < 30.0:
        db.add(
            FarmAlert(
                category="irrigation",
                severity="critical",
                title=f"Low Moisture Alert from {payload.node_id}",
                message=f"Soil moisture dropped to {payload.soil_moisture_pct}% in Zone {payload.zone_id}. Immediate drip irrigation advised.",
                zone_id=payload.zone_id,
                source=payload.node_id,
                is_simulated=payload.is_simulated,
            )
        )
    elif payload.soil_ph < 5.3 or payload.soil_ph > 7.9:
        db.add(
            FarmAlert(
                category="sensor",
                severity="warning",
                title=f"Soil pH Out of Optimal Range ({payload.node_id})",
                message=f"Measured pH is {payload.soil_ph}. Review nutrient lockup risk.",
                zone_id=payload.zone_id,
                source=payload.node_id,
                is_simulated=payload.is_simulated,
            )
        )

    db.commit()
    db.refresh(reading)

    mqtt_bridge.publish(
        f"solarfarm/sensors/{payload.node_id}/telemetry",
        payload.model_dump(),
        is_simulated=payload.is_simulated,
    )
    return reading


@router.get("/mqtt")
def get_mqtt_status():
    return mqtt_bridge.get_architecture_info()


@router.get("/reports/export")
def export_farm_report(
    format: str = Query(default="json", pattern="^(json|csv)$"),
    db: Session = Depends(get_db),
):
    zones = db.scalars(select(FarmZone)).all()
    arrays = db.scalars(select(SolarArray)).all()
    battery = db.scalar(select(BatteryBank).limit(1))
    robots = db.scalars(select(RobotUnit)).all()
    monthly = db.scalars(select(EnergyLog).where(EnergyLog.granularity == "monthly")).all()

    if format == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow([
            "Period",
            "Solar_Generated_kWh",
            "Irrigation_kWh",
            "Robotics_kWh",
            "Avg_Battery_SoC_%",
            "Avg_Soil_Moisture_%",
            "Water_Used_Liters",
            "Robot_Tasks",
            "Crop_Yield_Index",
            "Simulated",
        ])
        for m in monthly:
            writer.writerow([
                m.period_label,
                m.solar_generated_kwh,
                m.irrigation_consumed_kwh,
                m.robotics_consumed_kwh,
                m.battery_soc_avg_pct,
                m.soil_moisture_avg_pct,
                m.water_used_liters,
                m.robot_tasks_completed,
                m.crop_yield_index,
                m.is_simulated,
            ])
        return Response(
            content=buf.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=solar_farm_ai_report.csv"},
        )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "is_simulated": True,
        "farm_area_ha": round(sum(z.area_hectares for z in zones), 1),
        "solar_capacity_kw": round(sum(a.capacity_kw for a in arrays), 1),
        "monthly_solar_kwh": round(sum(a.monthly_energy_kwh for a in arrays), 1),
        "battery_soc_pct": battery.soc_pct if battery else 0.0,
        "active_robots": sum(1 for r in robots if r.status == "Active"),
        "estimated_water_saved_pct": 26.4,
        "estimated_diesel_co2_offset_kg": 11420.0,
        "monthly_records": [
            {
                "period": m.period_label,
                "solar_generated_kwh": m.solar_generated_kwh,
                "water_used_liters": m.water_used_liters,
                "robot_tasks_completed": m.robot_tasks_completed,
                "crop_yield_index": m.crop_yield_index,
            }
            for m in monthly
        ],
    }
