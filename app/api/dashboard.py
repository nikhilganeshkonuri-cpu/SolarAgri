from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.farm import (
    BatteryBank,
    EnergyLog,
    FarmAlert,
    FarmZone,
    RobotUnit,
    SensorReading,
    SolarArray,
)
from app.schemas.farm import EnergyLogOut, FarmAlertOut, ZoneOut

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    zones = db.scalars(select(FarmZone)).all()
    arrays = db.scalars(select(SolarArray)).all()
    battery = db.scalar(select(BatteryBank).limit(1))
    robots = db.scalars(select(RobotUnit)).all()
    alerts = db.scalars(
        select(FarmAlert).order_by(FarmAlert.acknowledged.asc(), FarmAlert.created_at.desc()).limit(10)
    ).all()

    latest_readings = []
    for z in zones:
        r = db.scalar(
            select(SensorReading)
            .where(SensorReading.zone_id == z.id)
            .order_by(SensorReading.recorded_at.desc())
            .limit(1)
        )
        if r:
            latest_readings.append(r)

    total_area = round(sum(z.area_hectares for z in zones), 1)
    active_robots = sum(1 for r in robots if r.status == "Active")
    total_power_kw = round(sum(a.current_power_kw for a in arrays), 2)
    daily_solar_kwh = round(sum(a.daily_energy_kwh for a in arrays), 1)
    avg_moisture = round(
        sum(r.soil_moisture_pct for r in latest_readings) / max(1, len(latest_readings)), 1
    )
    avg_temp = round(
        sum(r.ambient_temp_c for r in latest_readings) / max(1, len(latest_readings)), 1
    )
    avg_humidity = round(
        sum(r.humidity_pct for r in latest_readings) / max(1, len(latest_readings)), 1
    )
    avg_irradiance = round(
        sum(r.solar_irradiance_wm2 for r in latest_readings) / max(1, len(latest_readings)), 0
    )
    active_irrigation_zones = sum(1 for z in zones if z.irrigation_active)
    avg_crop_health = round(sum(z.crop_health_score for z in zones) / max(1, len(zones)), 1)

    total_water_today = round(
        sum((r.water_flow_lpm * 35.0) for r in latest_readings) + 2840.0, 0
    )

    return {
        "project_name": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "simulation_mode": settings.SIMULATION_MODE,
        "hardware_bridge_enabled": settings.HARDWARE_BRIDGE_ENABLED,
        "kpis": {
            "total_farm_area_ha": total_area,
            "active_robots": active_robots,
            "total_robots": len(robots),
            "solar_power_kw": total_power_kw,
            "solar_daily_kwh": daily_solar_kwh,
            "battery_soc_pct": battery.soc_pct if battery else 0.0,
            "battery_status": battery.status if battery else "Unknown",
            "soil_moisture_pct": avg_moisture,
            "ambient_temp_c": avg_temp,
            "humidity_pct": avg_humidity,
            "water_consumption_liters": total_water_today,
            "crop_health_score": avg_crop_health,
            "crop_health_label": "Optimal" if avg_crop_health >= 88 else "Watch",
            "irrigation_status": f"{active_irrigation_zones}/{len(zones)} Zones Active"
            if active_irrigation_zones
            else "Standby (Auto-Ready)",
        },
        "weather": {
            "condition": "Clear Sunny Microclimate" if avg_irradiance > 600 else "Partly Shaded",
            "temp_c": avg_temp,
            "humidity_pct": avg_humidity,
            "irradiance_wm2": avg_irradiance,
            "wind_kmh": 11.4,
            "uv_index": 7.2 if avg_irradiance > 650 else 4.1,
            "is_simulated": True,
        },
        "zones": [ZoneOut.model_validate(z) for z in zones],
        "alerts": [FarmAlertOut.model_validate(a) for a in alerts],
        "latest_readings": [
            {
                "zone_id": r.zone_id,
                "node_id": r.node_id,
                "soil_moisture_pct": r.soil_moisture_pct,
                "soil_temp_c": r.soil_temp_c,
                "ambient_temp_c": r.ambient_temp_c,
                "humidity_pct": r.humidity_pct,
                "soil_ph": r.soil_ph,
                "solar_irradiance_wm2": r.solar_irradiance_wm2,
                "water_flow_lpm": r.water_flow_lpm,
                "is_simulated": r.is_simulated,
                "recorded_at": r.recorded_at,
            }
            for r in latest_readings
        ],
    }


@router.get("/analytics", response_model=list[EnergyLogOut])
def get_analytics(
    granularity: str = Query(default="daily", pattern="^(daily|weekly|monthly)$"),
    db: Session = Depends(get_db),
):
    rows = db.scalars(
        select(EnergyLog).where(EnergyLog.granularity == granularity).order_by(EnergyLog.id.asc())
    ).all()
    return rows


@router.get("/alerts", response_model=list[FarmAlertOut])
def list_alerts(db: Session = Depends(get_db)):
    return db.scalars(select(FarmAlert).order_by(FarmAlert.created_at.desc()).limit(25)).all()


@router.post("/alerts/{alert_id}/acknowledge", response_model=FarmAlertOut)
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.get(FarmAlert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.acknowledged = True
    db.commit()
    db.refresh(alert)
    return alert
