from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class FarmZone(Base):
    __tablename__ = "farm_zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    area_hectares: Mapped[float] = mapped_column(Float, default=4.5)
    crop_type: Mapped[str] = mapped_column(String(80))
    growth_stage: Mapped[str] = mapped_column(String(64), default="Vegetative")
    soil_type: Mapped[str] = mapped_column(String(64), default="Loamy")
    shade_ratio_pct: Mapped[float] = mapped_column(Float, default=35.0)
    irrigation_active: Mapped[bool] = mapped_column(Boolean, default=False)
    target_moisture_pct: Mapped[float] = mapped_column(Float, default=42.0)
    water_budget_liters: Mapped[float] = mapped_column(Float, default=4500.0)
    crop_health_score: Mapped[float] = mapped_column(Float, default=91.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SolarArray(Base):
    __tablename__ = "solar_arrays"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("farm_zones.id"))
    capacity_kw: Mapped[float] = mapped_column(Float, default=25.0)
    panel_count: Mapped[int] = mapped_column(Integer, default=60)
    tilt_angle_deg: Mapped[float] = mapped_column(Float, default=28.0)
    current_power_kw: Mapped[float] = mapped_column(Float, default=18.4)
    daily_energy_kwh: Mapped[float] = mapped_column(Float, default=112.5)
    monthly_energy_kwh: Mapped[float] = mapped_column(Float, default=3240.0)
    efficiency_pct: Mapped[float] = mapped_column(Float, default=94.2)
    panel_temp_c: Mapped[float] = mapped_column(Float, default=38.5)
    shade_mode: Mapped[str] = mapped_column(String(48), default="Adaptive Agrivoltaic")
    status: Mapped[str] = mapped_column(String(32), default="Generating")
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class BatteryBank(Base):
    __tablename__ = "battery_banks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    capacity_kwh: Mapped[float] = mapped_column(Float, default=240.0)
    soc_pct: Mapped[float] = mapped_column(Float, default=82.0)
    charge_rate_kw: Mapped[float] = mapped_column(Float, default=14.2)
    discharge_rate_kw: Mapped[float] = mapped_column(Float, default=6.8)
    voltage_v: Mapped[float] = mapped_column(Float, default=51.4)
    health_pct: Mapped[float] = mapped_column(Float, default=97.0)
    autonomy_hours: Mapped[float] = mapped_column(Float, default=16.5)
    status: Mapped[str] = mapped_column(String(32), default="Charging")
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class RobotUnit(Base):
    __tablename__ = "robot_units"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    model_type: Mapped[str] = mapped_column(String(80))
    battery_pct: Mapped[float] = mapped_column(Float, default=86.0)
    solar_charging: Mapped[bool] = mapped_column(Boolean, default=True)
    status: Mapped[str] = mapped_column(String(32), default="Active")
    current_activity: Mapped[str] = mapped_column(String(140))
    zone_id: Mapped[int] = mapped_column(ForeignKey("farm_zones.id"))
    pos_x: Mapped[float] = mapped_column(Float, default=25.0)
    pos_y: Mapped[float] = mapped_column(Float, default=40.0)
    operating_hours: Mapped[float] = mapped_column(Float, default=142.5)
    task_completion_pct: Mapped[float] = mapped_column(Float, default=68.0)
    maintenance_alert: Mapped[str | None] = mapped_column(String(200), nullable=True)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class RobotTask(Base):
    __tablename__ = "robot_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("robot_units.id"))
    zone_id: Mapped[int] = mapped_column(ForeignKey("farm_zones.id"))
    task_type: Mapped[str] = mapped_column(String(32), index=True)  # seeding, weeding, irrigation, scouting
    title: Mapped[str] = mapped_column(String(140))
    status: Mapped[str] = mapped_column(String(32), default="in_progress")
    progress_pct: Mapped[float] = mapped_column(Float, default=0.0)
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SensorNode(Base):
    __tablename__ = "sensor_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    node_id: Mapped[str] = mapped_column(String(48), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    zone_id: Mapped[int] = mapped_column(ForeignKey("farm_zones.id"))
    protocol: Mapped[str] = mapped_column(String(48), default="MQTT/ESP32-Sim")
    mqtt_topic: Mapped[str] = mapped_column(String(120))
    rssi_dbm: Mapped[int] = mapped_column(Integer, default=-64)
    battery_v: Mapped[float] = mapped_column(Float, default=3.92)
    status: Mapped[str] = mapped_column(String(32), default="Online (Simulated)")
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    node_id: Mapped[str] = mapped_column(String(48), index=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("farm_zones.id"), index=True)
    soil_moisture_pct: Mapped[float] = mapped_column(Float)
    soil_temp_c: Mapped[float] = mapped_column(Float)
    ambient_temp_c: Mapped[float] = mapped_column(Float)
    humidity_pct: Mapped[float] = mapped_column(Float)
    soil_ph: Mapped[float] = mapped_column(Float)
    solar_irradiance_wm2: Mapped[float] = mapped_column(Float)
    water_flow_lpm: Mapped[float] = mapped_column(Float, default=0.0)
    rain_mm: Mapped[float] = mapped_column(Float, default=0.0)
    ec_ms_cm: Mapped[float] = mapped_column(Float, default=1.45)
    nitrogen_ppm: Mapped[float] = mapped_column(Float, default=46.0)
    phosphorus_ppm: Mapped[float] = mapped_column(Float, default=32.0)
    potassium_ppm: Mapped[float] = mapped_column(Float, default=41.0)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)


class EnergyLog(Base):
    __tablename__ = "energy_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    period_label: Mapped[str] = mapped_column(String(32), index=True)
    granularity: Mapped[str] = mapped_column(String(16), index=True)  # daily, weekly, monthly
    solar_generated_kwh: Mapped[float] = mapped_column(Float)
    irrigation_consumed_kwh: Mapped[float] = mapped_column(Float)
    robotics_consumed_kwh: Mapped[float] = mapped_column(Float)
    auxiliary_consumed_kwh: Mapped[float] = mapped_column(Float)
    battery_soc_avg_pct: Mapped[float] = mapped_column(Float)
    soil_moisture_avg_pct: Mapped[float] = mapped_column(Float)
    water_used_liters: Mapped[float] = mapped_column(Float)
    robot_tasks_completed: Mapped[int] = mapped_column(Integer, default=12)
    crop_yield_index: Mapped[float] = mapped_column(Float, default=88.0)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class FarmAlert(Base):
    __tablename__ = "farm_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    category: Mapped[str] = mapped_column(String(32), index=True)
    severity: Mapped[str] = mapped_column(String(16), index=True)
    title: Mapped[str] = mapped_column(String(160))
    message: Mapped[str] = mapped_column(Text)
    zone_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source: Mapped[str] = mapped_column(String(64), default="AI Analytics Engine")
    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)


class AdvisoryLog(Base):
    __tablename__ = "advisory_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    crop_name: Mapped[str] = mapped_column(String(80))
    soil_type: Mapped[str] = mapped_column(String(64))
    question: Mapped[str] = mapped_column(Text)
    response_summary: Mapped[str] = mapped_column(Text)
    engine_mode: Mapped[str] = mapped_column(String(32), default="rule_based_ml")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
