from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class ZoneOut(BaseModel):
    id: int
    code: str
    name: str
    area_hectares: float
    crop_type: str
    growth_stage: str
    soil_type: str
    shade_ratio_pct: float
    irrigation_active: bool
    target_moisture_pct: float
    water_budget_liters: float
    crop_health_score: float

    model_config = {"from_attributes": True}


class SolarArrayOut(BaseModel):
    id: int
    name: str
    zone_id: int
    capacity_kw: float
    panel_count: int
    tilt_angle_deg: float
    current_power_kw: float
    daily_energy_kwh: float
    monthly_energy_kwh: float
    efficiency_pct: float
    panel_temp_c: float
    shade_mode: str
    status: str
    is_simulated: bool

    model_config = {"from_attributes": True}


class SolarTiltUpdate(BaseModel):
    tilt_angle_deg: float = Field(ge=0.0, le=65.0)
    shade_mode: str = Field(default="Adaptive Agrivoltaic", max_length=48)


class BatteryBankOut(BaseModel):
    id: int
    name: str
    capacity_kwh: float
    soc_pct: float
    charge_rate_kw: float
    discharge_rate_kw: float
    voltage_v: float
    health_pct: float
    autonomy_hours: float
    status: str
    is_simulated: bool

    model_config = {"from_attributes": True}


class RobotUnitOut(BaseModel):
    id: int
    code: str
    name: str
    model_type: str
    battery_pct: float
    solar_charging: bool
    status: str
    current_activity: str
    zone_id: int
    pos_x: float
    pos_y: float
    operating_hours: float
    task_completion_pct: float
    maintenance_alert: str | None
    is_simulated: bool
    updated_at: datetime

    model_config = {"from_attributes": True}


class RobotTaskOut(BaseModel):
    id: int
    robot_id: int
    zone_id: int
    task_type: str
    title: str
    status: str
    progress_pct: float
    details_json: str
    is_simulated: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RobotCommandRequest(BaseModel):
    action: str = Field(..., description="start_seeding | start_weeding | start_irrigation | start_scouting | return_to_charge | pause")
    zone_id: int = 1
    crop_seed: str | None = "Tomato Hybrid"
    seed_quantity_kg: float | None = 12.0
    plant_spacing_cm: float | None = 35.0
    irrigation_liters: float | None = 250.0


class SensorNodeOut(BaseModel):
    id: int
    node_id: str
    name: str
    zone_id: int
    protocol: str
    mqtt_topic: str
    rssi_dbm: int
    battery_v: float
    status: str
    is_simulated: bool
    last_seen: datetime

    model_config = {"from_attributes": True}


class SensorReadingOut(BaseModel):
    id: int
    node_id: str
    zone_id: int
    soil_moisture_pct: float
    soil_temp_c: float
    ambient_temp_c: float
    humidity_pct: float
    soil_ph: float
    solar_irradiance_wm2: float
    water_flow_lpm: float
    rain_mm: float
    ec_ms_cm: float
    nitrogen_ppm: float
    phosphorus_ppm: float
    potassium_ppm: float
    is_simulated: bool
    recorded_at: datetime

    model_config = {"from_attributes": True}


class ESP32TelemetryIn(BaseModel):
    node_id: str = Field(..., min_length=2, max_length=48)
    zone_id: int = Field(default=1, ge=1)
    soil_moisture_pct: float = Field(..., ge=0.0, le=100.0)
    soil_temp_c: float = Field(default=24.0, ge=-10.0, le=60.0)
    ambient_temp_c: float = Field(..., ge=-20.0, le=65.0)
    humidity_pct: float = Field(..., ge=0.0, le=100.0)
    soil_ph: float = Field(default=6.5, ge=3.0, le=10.0)
    solar_irradiance_wm2: float = Field(default=720.0, ge=0.0, le=1500.0)
    water_flow_lpm: float = Field(default=0.0, ge=0.0, le=500.0)
    rain_mm: float = Field(default=0.0, ge=0.0, le=300.0)
    ec_ms_cm: float = Field(default=1.4, ge=0.0, le=10.0)
    nitrogen_ppm: float = Field(default=45.0, ge=0.0, le=500.0)
    phosphorus_ppm: float = Field(default=30.0, ge=0.0, le=500.0)
    potassium_ppm: float = Field(default=40.0, ge=0.0, le=500.0)
    is_simulated: bool = False


class EnergyLogOut(BaseModel):
    id: int
    period_label: str
    granularity: str
    solar_generated_kwh: float
    irrigation_consumed_kwh: float
    robotics_consumed_kwh: float
    auxiliary_consumed_kwh: float
    battery_soc_avg_pct: float
    soil_moisture_avg_pct: float
    water_used_liters: float
    robot_tasks_completed: int
    crop_yield_index: float
    is_simulated: bool

    model_config = {"from_attributes": True}


class FarmAlertOut(BaseModel):
    id: int
    category: str
    severity: str
    title: str
    message: str
    zone_id: int | None
    source: str
    acknowledged: bool
    is_simulated: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AdvisoryInput(BaseModel):
    crop_name: str = Field(..., min_length=1, max_length=80)
    soil_type: str = Field(default="Loamy", max_length=64)
    soil_moisture: float = Field(..., ge=0.0, le=100.0)
    temperature: float = Field(..., ge=-10.0, le=60.0)
    humidity: float = Field(..., ge=0.0, le=100.0)
    ph_value: float = Field(..., ge=3.0, le=10.0)
    location: str = Field(default="Semi-Arid Agrivoltaic Zone", max_length=120)
    season: str = Field(default="Summer", max_length=40)
    available_water: float = Field(default=3500.0, ge=0.0)


class AdvisoryChatRequest(BaseModel):
    advisory_input: AdvisoryInput
    question: str = Field(..., min_length=1, max_length=1000)
    disease_context: str | None = None


class AdvisoryReportOut(BaseModel):
    suitability_score: float
    suitability_verdict: str
    recommended_alternatives: list[str]
    crop_suitability: str
    irrigation_recommendation: str
    soil_health_recommendation: str
    fertilizer_guidance: str
    weather_advice: str
    disease_identification: str
    crop_growth_monitoring: str
    pest_management: str
    harvest_readiness: str
    disclaimer: str
    engine_mode: str


class ChatResponseOut(BaseModel):
    answer: str
    engine_mode: str
    structured_report: AdvisoryReportOut
    disclaimer: str


class VisionAnalysisOut(BaseModel):
    mode: str
    summary: str
    primary_label: str
    confidence_pct: float
    affected_area_pct: float
    weed_coverage_pct: float | None = None
    detections: list[dict[str, Any]]
    recommended_action: str
    annotated_image_base64: str
    disclaimer: str
    is_simulated_hardware: bool = True
