import type {
  AdvisoryInput,
  AdvisoryReport,
  AgrivoltaicsOverview,
  DashboardSummary,
  EnergyLog,
  RobotTask,
  RobotUnit,
  SensorNode,
  SensorReading,
  VisionAnalysis,
} from '../types/farm';

const API_BASE = '/api/v1';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      ...(init?.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...init?.headers,
    },
    ...init,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getDashboardSummary: () => request<DashboardSummary>('/dashboard/summary'),
  getAnalytics: (granularity: 'daily' | 'weekly' | 'monthly') =>
    request<EnergyLog[]>(`/dashboard/analytics?granularity=${granularity}`),
  acknowledgeAlert: (alertId: number) =>
    request(`/dashboard/alerts/${alertId}/acknowledge`, { method: 'POST' }),

  getAgrivoltaicsOverview: () => request<AgrivoltaicsOverview>('/agrivoltaics/overview'),
  updateSolarTilt: (arrayId: number, tilt_angle_deg: number, shade_mode: string) =>
    request(`/agrivoltaics/arrays/${arrayId}/tilt`, {
      method: 'PATCH',
      body: JSON.stringify({ tilt_angle_deg, shade_mode }),
    }),
  toggleZoneIrrigation: (zoneId: number, active: boolean) =>
    request(`/agrivoltaics/zones/${zoneId}/irrigation`, {
      method: 'POST',
      body: JSON.stringify({ active }),
    }),

  getRobots: () =>
    request<{
      simulation_notice: string;
      hardware_bridge_enabled: boolean;
      robots: RobotUnit[];
      tasks: RobotTask[];
      zones: { id: number; code: string; name: string; crop_type: string }[];
    }>('/robots/'),
  sendRobotCommand: (
    robotId: number,
    payload: {
      action: string;
      zone_id: number;
      crop_seed?: string;
      seed_quantity_kg?: number;
      plant_spacing_cm?: number;
      irrigation_liters?: number;
    },
  ) =>
    request(`/robots/${robotId}/command`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  analyzeVisionFile: (mode: 'weed' | 'disease', file: File) => {
    const form = new FormData();
    form.append('file', file);
    return request<VisionAnalysis>(`/robots/vision/analyze?mode=${mode}`, {
      method: 'POST',
      body: form,
    });
  },
  analyzeSampleVision: (kind: 'weed' | 'disease') =>
    request<VisionAnalysis>(`/robots/vision/analyze-sample/${kind}`, { method: 'POST' }),

  getAdvisoryReport: (input: AdvisoryInput) =>
    request<AdvisoryReport>('/advisory/report', {
      method: 'POST',
      body: JSON.stringify(input),
    }),
  chatAgriSmart: (advisory_input: AdvisoryInput, question: string, disease_context?: string) =>
    request<{
      answer: string;
      engine_mode: string;
      structured_report: AdvisoryReport;
      disclaimer: string;
    }>('/advisory/chat', {
      method: 'POST',
      body: JSON.stringify({ advisory_input, question, disease_context }),
    }),

  getSensorNodes: () => request<SensorNode[]>('/sensors/nodes'),
  getSensorReadings: (zoneId?: number, limit = 40) => {
    const qs = new URLSearchParams({ limit: String(limit) });
    if (zoneId) qs.set('zone_id', String(zoneId));
    return request<SensorReading[]>(`/sensors/readings?${qs.toString()}`);
  },
  ingestTelemetry: (payload: Record<string, unknown>) =>
    request<SensorReading>('/sensors/ingest', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getMqttInfo: () =>
    request<{
      mqtt_enabled: boolean;
      broker_connected: boolean;
      broker_host: string;
      broker_port: number;
      mode: string;
      topics: Record<string, string>;
      recent_messages: {
        topic: string;
        payload: Record<string, unknown>;
        is_simulated: boolean;
        timestamp: string;
        transport: string;
      }[];
    }>('/sensors/mqtt'),
  getExportReportJson: () => request<Record<string, unknown>>('/sensors/reports/export?format=json'),
};
