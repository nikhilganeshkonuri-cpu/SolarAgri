from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.iot.mqtt_service import mqtt_bridge
from app.models.farm import BatteryBank, EnergyLog, FarmZone, SolarArray
from app.schemas.farm import BatteryBankOut, SolarArrayOut, SolarTiltUpdate, ZoneOut

router = APIRouter(prefix="/agrivoltaics", tags=["Agrivoltaics"])


class IrrigationToggle(BaseModel):
    active: bool


@router.get("/overview")
def get_agrivoltaics_overview(db: Session = Depends(get_db)):
    zones = db.scalars(select(FarmZone).order_by(FarmZone.id.asc())).all()
    arrays = db.scalars(select(SolarArray).order_by(SolarArray.id.asc())).all()
    battery = db.scalar(select(BatteryBank).limit(1))
    monthly = db.scalars(
        select(EnergyLog).where(EnergyLog.granularity == "monthly").order_by(EnergyLog.id.asc())
    ).all()

    total_capacity_kw = round(sum(a.capacity_kw for a in arrays), 1)
    current_generation_kw = round(sum(a.current_power_kw for a in arrays), 2)
    daily_kwh = round(sum(a.daily_energy_kwh for a in arrays), 1)
    monthly_kwh = round(sum(a.monthly_energy_kwh for a in arrays), 1)

    irrigation_load_kw = round(sum(6.4 for z in zones if z.irrigation_active) + 3.2, 1)
    equipment_load_kw = round(irrigation_load_kw + 7.8, 1)  # pumps + sensors + cold storage
    robotics_available_kw = round(max(0.0, current_generation_kw - equipment_load_kw), 2)

    return {
        "is_simulated": True,
        "summary": {
            "total_capacity_kw": total_capacity_kw,
            "current_generation_kw": current_generation_kw,
            "daily_energy_kwh": daily_kwh,
            "monthly_energy_kwh": monthly_kwh,
            "equipment_consumption_kw": equipment_load_kw,
            "irrigation_pump_kw": irrigation_load_kw,
            "available_for_robotics_kw": robotics_available_kw,
            "avg_panel_efficiency_pct": round(sum(a.efficiency_pct for a in arrays) / max(1, len(arrays)), 1),
            "land_equivalent_ratio": 1.62,
            "evaporation_reduction_pct": 24.5,
            "canopy_cooling_c": 3.2,
        },
        "battery": BatteryBankOut.model_validate(battery) if battery else None,
        "arrays": [SolarArrayOut.model_validate(a) for a in arrays],
        "zones": [ZoneOut.model_validate(z) for z in zones],
        "synergy_series": [
            {
                "month": m.period_label,
                "solar_mwh": round(m.solar_generated_kwh / 1000.0, 2),
                "crop_yield_index": m.crop_yield_index,
                "water_saved_kl": round((410000 - m.water_used_liters) / 1000.0, 1),
            }
            for m in monthly
        ],
    }


@router.patch("/arrays/{array_id}/tilt", response_model=SolarArrayOut)
def update_array_tilt(array_id: int, payload: SolarTiltUpdate, db: Session = Depends(get_db)):
    arr = db.get(SolarArray, array_id)
    if not arr:
        raise HTTPException(status_code=404, detail="Solar array not found")
    arr.tilt_angle_deg = payload.tilt_angle_deg
    arr.shade_mode = payload.shade_mode

    zone = db.get(FarmZone, arr.zone_id)
    if zone:
        # Higher tilt reduces direct midday ground shadow slightly or shifts shade profile
        zone.shade_ratio_pct = round(max(18.0, min(55.0, 48.0 - abs(payload.tilt_angle_deg - 35.0) * 0.6)), 1)

    db.commit()
    db.refresh(arr)
    return arr


@router.post("/zones/{zone_id}/irrigation", response_model=ZoneOut)
def toggle_zone_irrigation(zone_id: int, payload: IrrigationToggle, db: Session = Depends(get_db)):
    zone = db.get(FarmZone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Farm zone not found")
    zone.irrigation_active = payload.active
    db.commit()
    db.refresh(zone)
    mqtt_bridge.publish(
        f"solarfarm/irrigation/{zone.code}/command",
        {"zone_id": zone.id, "zone_code": zone.code, "irrigation_active": zone.irrigation_active, "simulated": True},
        is_simulated=True,
    )
    return zone
