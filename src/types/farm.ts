export interface FarmZone {
  id: number;
  code: string;
  name: string;
  area_hectares: number;
  crop_type: string;
  growth_stage: string;
  soil_type: string;
  shade_ratio_pct: number;
  irrigation_active: boolean;
  target_moisture_pct: number;
  water_budget_liters: number;
  crop_health_score: number;
}

export interface FarmAlert {
  id: number;
  category: string;
  severity: 'info' | 'warning' | 'critical';
  title: string;
  message: string;
  zone_id: number | null;
  source: string;
  acknowledged: boolean;
  is_simulated: boolean;
  created_at: string;
}

export interface SensorReading {
  id?: number;
  node_id: string;
  zone_id: number;
  soil_moisture_pct: number;
  soil_temp_c: number;
  ambient_temp_c: number;
  humidity_pct: number;
  soil_ph: number;
  solar_irradiance_wm2: number;
  water_flow_lpm: number;
  rain_mm?: number;
  ec_ms_cm?: number;
  nitrogen_ppm?: number;
  phosphorus_ppm?: number;
  potassium_ppm?: number;
  is_simulated: boolean;
  recorded_at: string;
}

export interface DashboardSummary {
  project_name: string;
  tagline: string;
  simulation_mode: boolean;
  hardware_bridge_enabled: boolean;
  kpis: {
    total_farm_area_ha: number;
    active_robots: number;
    total_robots: number;
    solar_power_kw: number;
    solar_daily_kwh: number;
    battery_soc_pct: number;
    battery_status: string;
    soil_moisture_pct: number;
    ambient_temp_c: number;
    humidity_pct: number;
    water_consumption_liters: number;
    crop_health_score: number;
    crop_health_label: string;
    irrigation_status: string;
  };
  weather: {
    condition: string;
    temp_c: number;
    humidity_pct: number;
    irradiance_wm2: number;
    wind_kmh: number;
    uv_index: number;
    is_simulated: boolean;
  };
  zones: FarmZone[];
  alerts: FarmAlert[];
  latest_readings: SensorReading[];
}

export interface EnergyLog {
  id: number;
  period_label: string;
  granularity: string;
  solar_generated_kwh: number;
  irrigation_consumed_kwh: number;
  robotics_consumed_kwh: number;
  auxiliary_consumed_kwh: number;
  battery_soc_avg_pct: number;
  soil_moisture_avg_pct: number;
  water_used_liters: number;
  robot_tasks_completed: number;
  crop_yield_index: number;
  is_simulated: boolean;
}

export interface SolarArray {
  id: number;
  name: string;
  zone_id: number;
  capacity_kw: number;
  panel_count: number;
  tilt_angle_deg: number;
  current_power_kw: number;
  daily_energy_kwh: number;
  monthly_energy_kwh: number;
  efficiency_pct: number;
  panel_temp_c: number;
  shade_mode: string;
  status: string;
  is_simulated: boolean;
}

export interface BatteryBank {
  id: number;
  name: string;
  capacity_kwh: number;
  soc_pct: number;
  charge_rate_kw: number;
  discharge_rate_kw: number;
  voltage_v: number;
  health_pct: number;
  autonomy_hours: number;
  status: string;
  is_simulated: boolean;
}

export interface AgrivoltaicsOverview {
  is_simulated: boolean;
  summary: {
    total_capacity_kw: number;
    current_generation_kw: number;
    daily_energy_kwh: number;
    monthly_energy_kwh: number;
    equipment_consumption_kw: number;
    irrigation_pump_kw: number;
    available_for_robotics_kw: number;
    avg_panel_efficiency_pct: number;
    land_equivalent_ratio: number;
    evaporation_reduction_pct: number;
    canopy_cooling_c: number;
  };
  battery: BatteryBank | null;
  arrays: SolarArray[];
  zones: FarmZone[];
  synergy_series: {
    month: string;
    solar_mwh: number;
    crop_yield_index: number;
    water_saved_kl: number;
  }[];
}

export interface RobotUnit {
  id: number;
  code: string;
  name: string;
  model_type: string;
  battery_pct: number;
  solar_charging: boolean;
  status: string;
  current_activity: string;
  zone_id: number;
  pos_x: number;
  pos_y: number;
  operating_hours: number;
  task_completion_pct: number;
  maintenance_alert: string | null;
  is_simulated: boolean;
  updated_at: string;
}

export interface RobotTask {
  id: number;
  robot_id: number;
  zone_id: number;
  task_type: 'seeding' | 'weeding' | 'irrigation' | 'scouting';
  title: string;
  status: string;
  progress_pct: number;
  details_json: string;
  is_simulated: boolean;
  created_at: string;
  updated_at: string;
}

export interface VisionAnalysis {
  mode: string;
  summary: string;
  primary_label: string;
  confidence_pct: number;
  affected_area_pct: number;
  weed_coverage_pct: number | null;
  detections: Record<string, unknown>[];
  recommended_action: string;
  annotated_image_base64: string;
  disclaimer: string;
  is_simulated_hardware: boolean;
}

export interface AdvisoryInput {
  crop_name: string;
  soil_type: string;
  soil_moisture: number;
  temperature: number;
  humidity: number;
  ph_value: number;
  location: string;
  season: string;
  available_water: number;
}

export interface AdvisoryReport {
  suitability_score: number;
  suitability_verdict: string;
  recommended_alternatives: string[];
  crop_suitability: string;
  irrigation_recommendation: string;
  soil_health_recommendation: string;
  fertilizer_guidance: string;
  weather_advice: string;
  disease_identification: string;
  crop_growth_monitoring: string;
  pest_management: string;
  harvest_readiness: string;
  disclaimer: string;
  engine_mode: string;
}

export interface SensorNode {
  id: number;
  node_id: string;
  name: string;
  zone_id: number;
  protocol: string;
  mqtt_topic: string;
  rssi_dbm: number;
  battery_v: number;
  status: string;
  is_simulated: boolean;
  last_seen: string;
}
