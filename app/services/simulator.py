"""
Database Seeding & Live Telemetry Simulator for SOLAR FARM AI.
Produces realistic, clearly labeled simulated readings for agrivoltaics,
autonomous solar robots, and ESP32 IoT sensor nodes.
"""

from __future__ import annotations

import json
import math
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.iot.mqtt_service import mqtt_bridge
from app.models.farm import (
    BatteryBank,
    EnergyLog,
    FarmAlert,
    FarmZone,
    RobotTask,
    RobotUnit,
    SensorNode,
    SensorReading,
    SolarArray,
)


def seed_initial_data(db: Session) -> None:
    if db.scalar(select(FarmZone.id).limit(1)) is not None:
        return

    zones = [
        FarmZone(
            code="ZONE-A",
            name="North Agrivoltaic Canopy",
            area_hectares=8.5,
            crop_type="Tomato",
            growth_stage="Flowering & Fruit Set",
            soil_type="Loamy",
            shade_ratio_pct=32.0,
            irrigation_active=True,
            target_moisture_pct=46.0,
            water_budget_liters=6200.0,
            crop_health_score=93.4,
        ),
        FarmZone(
            code="ZONE-B",
            name="East Leafy Greens Block",
            area_hectares=6.2,
            crop_type="Lettuce",
            growth_stage="Mid-Vegetative",
            soil_type="Sandy Loam",
            shade_ratio_pct=42.0,
            irrigation_active=False,
            target_moisture_pct=52.0,
            water_budget_liters=4400.0,
            crop_health_score=95.1,
        ),
        FarmZone(
            code="ZONE-C",
            name="South Pepper & Berry Terrace",
            area_hectares=5.8,
            crop_type="Bell Pepper",
            growth_stage="Fruiting",
            soil_type="Loamy",
            shade_ratio_pct=28.0,
            irrigation_active=False,
            target_moisture_pct=44.0,
            water_budget_liters=4800.0,
            crop_health_score=87.6,
        ),
        FarmZone(
            code="ZONE-D",
            name="West High-Clearance Cereal Plot",
            area_hectares=4.5,
            crop_type="Spinach",
            growth_stage="Pre-Harvest",
            soil_type="Clay Loam",
            shade_ratio_pct=38.0,
            irrigation_active=False,
            target_moisture_pct=48.0,
            water_budget_liters=3600.0,
            crop_health_score=90.8,
        ),
    ]
    db.add_all(zones)
    db.flush()

    arrays = [
        SolarArray(
            name="Array North-Alpha (Bifacial 3.8m)",
            zone_id=zones[0].id,
            capacity_kw=42.0,
            panel_count=96,
            tilt_angle_deg=26.0,
            current_power_kw=33.8,
            daily_energy_kwh=218.4,
            monthly_energy_kwh=6140.0,
            efficiency_pct=95.2,
            panel_temp_c=37.4,
            shade_mode="Adaptive Agrivoltaic",
            status="Generating",
        ),
        SolarArray(
            name="Array East-Beta (High-Shade Tracker)",
            zone_id=zones[1].id,
            capacity_kw=36.0,
            panel_count=84,
            tilt_angle_deg=34.0,
            current_power_kw=27.9,
            daily_energy_kwh=184.2,
            monthly_energy_kwh=5190.0,
            efficiency_pct=94.1,
            panel_temp_c=36.1,
            shade_mode="Canopy Cooling (42% Shade)",
            status="Generating",
        ),
        SolarArray(
            name="Array South-Gamma (Drip Pump Microgrid)",
            zone_id=zones[2].id,
            capacity_kw=32.0,
            panel_count=72,
            tilt_angle_deg=24.0,
            current_power_kw=25.4,
            daily_energy_kwh=168.7,
            monthly_energy_kwh=4780.0,
            efficiency_pct=93.6,
            panel_temp_c=39.0,
            shade_mode="Max Irradiance",
            status="Generating",
        ),
        SolarArray(
            name="Array West-Delta (Robot Dock Canopy)",
            zone_id=zones[3].id,
            capacity_kw=28.0,
            panel_count=64,
            tilt_angle_deg=30.0,
            current_power_kw=21.6,
            daily_energy_kwh=144.8,
            monthly_energy_kwh=4120.0,
            efficiency_pct=94.8,
            panel_temp_c=36.8,
            shade_mode="Balanced Dual-Use",
            status="Generating",
        ),
    ]
    db.add_all(arrays)

    battery = BatteryBank(
        name="LiFePO4 Microgrid Vault #1",
        capacity_kwh=320.0,
        soc_pct=84.5,
        charge_rate_kw=28.4,
        discharge_rate_kw=14.6,
        voltage_v=52.2,
        health_pct=98.1,
        autonomy_hours=18.2,
        status="Charging (Solar Surplus)",
    )
    db.add(battery)

    robots = [
        RobotUnit(
            code="AGRI-SEED-01",
            name="HeliosSeeder X1",
            model_type="Precision Solar Seeder",
            battery_pct=88.0,
            solar_charging=True,
            status="Active",
            current_activity="Precision seeding Tomato Hybrid rows in Zone A",
            zone_id=zones[0].id,
            pos_x=28.0,
            pos_y=32.0,
            operating_hours=214.5,
            task_completion_pct=74.0,
            maintenance_alert=None,
        ),
        RobotUnit(
            code="AGRI-WEED-02",
            name="SolarWeed VisionBot",
            model_type="AI Optical Mechanical Weeder",
            battery_pct=76.0,
            solar_charging=True,
            status="Active",
            current_activity="Inter-row weed detection & rotary hoeing in Zone B",
            zone_id=zones[1].id,
            pos_x=68.0,
            pos_y=28.0,
            operating_hours=318.2,
            task_completion_pct=61.0,
            maintenance_alert="Rotary blade calibration due in 18 hrs",
        ),
        RobotUnit(
            code="AGRI-IRRI-03",
            name="AquaRover DripGuard",
            model_type="Smart Irrigation & Valve Rover",
            battery_pct=93.0,
            solar_charging=True,
            status="Active",
            current_activity="Checking soil tension & modulating Zone C drip manifolds",
            zone_id=zones[2].id,
            pos_x=32.0,
            pos_y=72.0,
            operating_hours=186.0,
            task_completion_pct=82.0,
            maintenance_alert=None,
        ),
        RobotUnit(
            code="AGRI-SCOUT-04",
            name="ChloroScan Scout",
            model_type="Multispectral Crop Health Scout",
            battery_pct=41.0,
            solar_charging=True,
            status="Charging",
            current_activity="Docking under West-Delta solar canopy for top-up",
            zone_id=zones[3].id,
            pos_x=74.0,
            pos_y=76.0,
            operating_hours=264.8,
            task_completion_pct=100.0,
            maintenance_alert=None,
        ),
    ]
    db.add_all(robots)
    db.flush()

    tasks = [
        RobotTask(
            robot_id=robots[0].id,
            zone_id=zones[0].id,
            task_type="seeding",
            title="Tomato Hybrid Precision Row Seeding",
            status="in_progress",
            progress_pct=74.0,
            details_json=json.dumps({
                "crop_seed": "Tomato Hybrid (Roma-AV)",
                "seed_quantity_kg": 14.5,
                "plant_spacing_cm": 35,
                "row_spacing_cm": 75,
                "depth_mm": 18,
            }),
        ),
        RobotTask(
            robot_id=robots[1].id,
            zone_id=zones[1].id,
            task_type="weeding",
            title="Autonomous Inter-Row Mechanical Weeding",
            status="in_progress",
            progress_pct=61.0,
            details_json=json.dumps({
                "weed_density_pct": 11.4,
                "weeds_removed_count": 482,
                "herbicide_saved_liters": 18.5,
            }),
        ),
        RobotTask(
            robot_id=robots[2].id,
            zone_id=zones[2].id,
            task_type="irrigation",
            title="Targeted Sub-Canopy Drip Pulse",
            status="in_progress",
            progress_pct=82.0,
            details_json=json.dumps({
                "target_moisture_pct": 44.0,
                "water_allocated_liters": 620,
                "flow_rate_lpm": 18.4,
            }),
        ),
        RobotTask(
            robot_id=robots[3].id,
            zone_id=zones[3].id,
            task_type="scouting",
            title="Spinach Canopy Disease & Chlorophyll Scan",
            status="completed",
            progress_pct=100.0,
            details_json=json.dumps({
                "plots_scanned": 24,
                "leaf_health_index": 91.2,
                "suspected_anomalies": 1,
            }),
        ),
    ]
    db.add_all(tasks)

    nodes = [
        SensorNode(
            node_id="ESP32-Z1-NORTH",
            name="North Canopy Soil & Microclimate Node",
            zone_id=zones[0].id,
            mqtt_topic="solarfarm/sensors/ESP32-Z1-NORTH/telemetry",
            rssi_dbm=-58,
            battery_v=4.04,
        ),
        SensorNode(
            node_id="ESP32-Z2-EAST",
            name="East Greens Moisture & NPK Node",
            zone_id=zones[1].id,
            mqtt_topic="solarfarm/sensors/ESP32-Z2-EAST/telemetry",
            rssi_dbm=-62,
            battery_v=3.96,
        ),
        SensorNode(
            node_id="ESP32-Z3-SOUTH",
            name="South Terrace Drip & pH Node",
            zone_id=zones[2].id,
            mqtt_topic="solarfarm/sensors/ESP32-Z3-SOUTH/telemetry",
            rssi_dbm=-67,
            battery_v=3.89,
        ),
        SensorNode(
            node_id="ESP32-Z4-WEST",
            name="West Plot Weather & Irradiance Node",
            zone_id=zones[3].id,
            mqtt_topic="solarfarm/sensors/ESP32-Z4-WEST/telemetry",
            rssi_dbm=-61,
            battery_v=4.01,
        ),
    ]
    db.add_all(nodes)
    db.flush()

    now = datetime.now(timezone.utc)
    base_readings = [
        (nodes[0].node_id, zones[0].id, 45.2, 22.8, 27.4, 58.0, 6.4, 825.0, 14.2, 0.0, 1.52, 48.0, 34.0, 44.0),
        (nodes[1].node_id, zones[1].id, 53.6, 20.9, 25.1, 64.0, 6.6, 610.0, 0.0, 0.0, 1.38, 54.0, 31.0, 40.0),
        (nodes[2].node_id, zones[2].id, 34.8, 24.4, 29.2, 51.0, 6.2, 890.0, 18.4, 0.0, 1.61, 41.0, 29.0, 38.0),
        (nodes[3].node_id, zones[3].id, 48.1, 21.7, 26.3, 60.0, 6.8, 765.0, 0.0, 0.0, 1.44, 50.0, 35.0, 42.0),
    ]
    for step in range(8):
        ts = now - timedelta(minutes=(7 - step) * 20)
        for n_id, z_id, sm, st, at, hum, ph, irr, flow, rain, ec, n, p, k in base_readings:
            jitter = math.sin(step + z_id) * 1.4
            db.add(
                SensorReading(
                    node_id=n_id,
                    zone_id=z_id,
                    soil_moisture_pct=round(sm + jitter, 1),
                    soil_temp_c=round(st + jitter * 0.25, 1),
                    ambient_temp_c=round(at + jitter * 0.4, 1),
                    humidity_pct=round(hum - jitter * 0.8, 1),
                    soil_ph=ph,
                    solar_irradiance_wm2=round(max(120.0, irr + jitter * 28.0), 1),
                    water_flow_lpm=flow,
                    rain_mm=rain,
                    ec_ms_cm=ec,
                    nitrogen_ppm=n,
                    phosphorus_ppm=p,
                    potassium_ppm=k,
                    is_simulated=True,
                    recorded_at=ts,
                )
            )

    # Seed Daily (24h points), Weekly (7 days), and Monthly (6 months) analytics
    daily_hours = ["06:00", "08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00"]
    daily_solar = [12.4, 48.2, 92.5, 124.8, 118.6, 82.0, 31.5, 4.2]
    for idx, label in enumerate(daily_hours):
        db.add(
            EnergyLog(
                period_label=label,
                granularity="daily",
                solar_generated_kwh=daily_solar[idx],
                irrigation_consumed_kwh=round(14.0 + (idx % 3) * 6.5, 1),
                robotics_consumed_kwh=round(9.5 + (idx % 4) * 3.8, 1),
                auxiliary_consumed_kwh=6.2,
                battery_soc_avg_pct=round(66.0 + idx * 3.2 if idx < 6 else 84.0 - (idx - 5) * 3.0, 1),
                soil_moisture_avg_pct=round(41.5 + math.sin(idx) * 3.2, 1),
                water_used_liters=round(420.0 + (idx % 3) * 280.0, 0),
                robot_tasks_completed=6 + idx * 2,
                crop_yield_index=round(89.0 + idx * 0.6, 1),
            )
        )

    for idx, day in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        db.add(
            EnergyLog(
                period_label=day,
                granularity="weekly",
                solar_generated_kwh=round(640.0 + (idx % 3) * 48.0, 1),
                irrigation_consumed_kwh=round(135.0 + (idx % 2) * 22.0, 1),
                robotics_consumed_kwh=round(94.0 + idx * 4.5, 1),
                auxiliary_consumed_kwh=48.0,
                battery_soc_avg_pct=round(79.0 + (idx % 4) * 2.1, 1),
                soil_moisture_avg_pct=round(44.2 + math.cos(idx) * 2.6, 1),
                water_used_liters=round(12400.0 - idx * 310.0, 0),
                robot_tasks_completed=38 + idx * 4,
                crop_yield_index=round(90.5 + idx * 0.4, 1),
            )
        )

    for idx, mon in enumerate(["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
        db.add(
            EnergyLog(
                period_label=mon,
                granularity="monthly",
                solar_generated_kwh=round(18400.0 + math.sin(idx) * 1450.0, 1),
                irrigation_consumed_kwh=round(3920.0 - idx * 140.0, 1),
                robotics_consumed_kwh=round(2740.0 + idx * 110.0, 1),
                auxiliary_consumed_kwh=1420.0,
                battery_soc_avg_pct=round(81.0 + idx * 0.7, 1),
                soil_moisture_avg_pct=round(45.0 + (idx % 3) * 1.4, 1),
                water_used_liters=round(362000.0 - idx * 9800.0, 0),
                robot_tasks_completed=920 + idx * 65,
                crop_yield_index=round(87.0 + idx * 1.2, 1),
            )
        )

    alerts = [
        FarmAlert(
            category="irrigation",
            severity="warning",
            title="Zone C Soil Moisture Dipping Below Target",
            message="Simulated ESP32-Z3-SOUTH reports 34.8% moisture (target 44%). AquaRover recommends a 20-minute solar drip pulse.",
            zone_id=zones[2].id,
            source="AgriSmart Irrigation AI",
        ),
        FarmAlert(
            category="solar",
            severity="info",
            title="Agrivoltaic Peak Surplus Available for Robotics",
            message="Total array output is 108.7 kW with Battery Vault at 84.5%. Surplus energy allocated to robot fast-charging.",
            zone_id=zones[0].id,
            source="Solar Energy Optimizer",
        ),
        FarmAlert(
            category="robot",
            severity="warning",
            title="SolarWeed VisionBot Maintenance Reminder",
            message="AGRI-WEED-02 rotary blade inspection recommended within 18 operating hours.",
            zone_id=zones[1].id,
            source="Fleet Telemetry Monitor",
        ),
    ]
    db.add_all(alerts)
    db.commit()


def tick_simulation(db: Session) -> None:
    if not settings.SIMULATION_MODE:
        return

    now = datetime.now(timezone.utc)
    hour_factor = max(0.18, math.sin(((now.hour + now.minute / 60.0) / 24.0) * math.pi))

    arrays = db.scalars(select(SolarArray)).all()
    total_gen_kw = 0.0
    for arr in arrays:
        tilt_bonus = 1.0 - abs(arr.tilt_angle_deg - 28.0) * 0.004
        new_kw = round(max(4.5, arr.capacity_kw * 0.85 * hour_factor * tilt_bonus + random.uniform(-1.2, 1.4)), 2)
        arr.current_power_kw = min(arr.capacity_kw, new_kw)
        arr.daily_energy_kwh = round(arr.daily_energy_kwh + arr.current_power_kw * (settings.SIMULATION_INTERVAL_SECONDS / 3600.0), 2)
        arr.panel_temp_c = round(31.0 + hour_factor * 11.5 + random.uniform(-0.5, 0.5), 1)
        arr.updated_at = now
        total_gen_kw += arr.current_power_kw

    battery = db.scalar(select(BatteryBank).limit(1))
    if battery:
        net_kw = total_gen_kw - battery.discharge_rate_kw
        delta_soc = (net_kw * (settings.SIMULATION_INTERVAL_SECONDS / 3600.0) / battery.capacity_kwh) * 100.0
        battery.soc_pct = round(max(25.0, min(98.5, battery.soc_pct + delta_soc + random.uniform(-0.08, 0.12))), 1)
        battery.charge_rate_kw = round(max(0.0, total_gen_kw * 0.32), 1)
        battery.status = "Charging (Solar Surplus)" if net_kw > 0 else "Discharging"
        battery.updated_at = now

    robots = db.scalars(select(RobotUnit)).all()
    for r in robots:
        if r.status == "Active":
            r.pos_x = round(max(8.0, min(92.0, r.pos_x + random.uniform(-2.8, 2.8))), 1)
            r.pos_y = round(max(10.0, min(90.0, r.pos_y + random.uniform(-2.5, 2.5))), 1)
            r.battery_pct = round(max(22.0, min(99.0, r.battery_pct + (0.25 if r.solar_charging else -0.35))), 1)
            r.task_completion_pct = round(min(100.0, r.task_completion_pct + random.uniform(0.3, 1.1)), 1)
            r.operating_hours = round(r.operating_hours + 0.01, 2)
        elif r.status == "Charging":
            r.battery_pct = round(min(100.0, r.battery_pct + 0.9), 1)
            if r.battery_pct >= 95.0:
                r.status = "Active"
                r.current_activity = "Resumed autonomous field patrol"
        r.updated_at = now

    # Advance active tasks
    tasks = db.scalars(select(RobotTask).where(RobotTask.status == "in_progress")).all()
    for t in tasks:
        t.progress_pct = round(min(100.0, t.progress_pct + random.uniform(0.4, 1.2)), 1)
        if t.progress_pct >= 100.0:
            t.status = "completed"
        t.updated_at = now

    # Emit one simulated sensor reading for a rotating node
    nodes = db.scalars(select(SensorNode)).all()
    if nodes:
        node = random.choice(nodes)
        latest = db.scalar(
            select(SensorReading).where(SensorReading.node_id == node.node_id).order_by(SensorReading.recorded_at.desc()).limit(1)
        )
        zone = db.get(FarmZone, node.zone_id)
        if latest:
            moisture_drift = 0.65 if (zone and zone.irrigation_active) else -0.22
            reading = SensorReading(
                node_id=node.node_id,
                zone_id=node.zone_id,
                soil_moisture_pct=round(max(22.0, min(74.0, latest.soil_moisture_pct + moisture_drift + random.uniform(-0.3, 0.3))), 1),
                soil_temp_c=round(max(12.0, min(35.0, latest.soil_temp_c + random.uniform(-0.2, 0.2))), 1),
                ambient_temp_c=round(max(14.0, min(40.0, latest.ambient_temp_c + random.uniform(-0.3, 0.3))), 1),
                humidity_pct=round(max(25.0, min(88.0, latest.humidity_pct + random.uniform(-0.6, 0.6))), 1),
                soil_ph=round(max(5.5, min(7.6, latest.soil_ph + random.uniform(-0.02, 0.02))), 2),
                solar_irradiance_wm2=round(max(80.0, min(1050.0, 960.0 * hour_factor + random.uniform(-25.0, 25.0))), 1),
                water_flow_lpm=round(16.5 + random.uniform(-1.5, 2.0), 1) if (zone and zone.irrigation_active) else 0.0,
                rain_mm=0.0,
                ec_ms_cm=latest.ec_ms_cm,
                nitrogen_ppm=latest.nitrogen_ppm,
                phosphorus_ppm=latest.phosphorus_ppm,
                potassium_ppm=latest.potassium_ppm,
                is_simulated=True,
                recorded_at=now,
            )
            db.add(reading)
            node.last_seen = now
            mqtt_bridge.publish(
                node.mqtt_topic,
                {
                    "node_id": node.node_id,
                    "zone_id": node.zone_id,
                    "soil_moisture_pct": reading.soil_moisture_pct,
                    "ambient_temp_c": reading.ambient_temp_c,
                    "humidity_pct": reading.humidity_pct,
                    "soil_ph": reading.soil_ph,
                    "solar_irradiance_wm2": reading.solar_irradiance_wm2,
                    "simulated": True,
                },
                is_simulated=True,
            )

    db.commit()
