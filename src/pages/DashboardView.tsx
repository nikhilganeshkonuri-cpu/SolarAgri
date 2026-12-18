import { useEffect, useState } from 'react';
import {
  Activity,
  BatteryCharging,
  Bot,
  CheckCircle2,
  CloudSun,
  Droplets,
  Gauge,
  Leaf,
  MapPin,
  Sun,
  Thermometer,
  Waves,
  Wind,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import type { DashboardSummary, EnergyLog } from '../types/farm';
import { ErrorState, LoadingState, SimulatedBadge, StatCard } from '../components/SharedUI';

export function DashboardView({ refreshTrigger }: { refreshTrigger: number }) {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [analytics, setAnalytics] = useState<EnergyLog[]>([]);
  const [granularity, setGranularity] = useState<'daily' | 'weekly' | 'monthly'>('daily');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async (gran = granularity) => {
    try {
      setError(null);
      const [sumRes, anaRes] = await Promise.all([
        api.getDashboardSummary(),
        api.getAnalytics(gran),
      ]);
      setSummary(sumRes);
      setAnalytics(anaRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData(granularity);
  }, [granularity, refreshTrigger]);

  const handleAckAlert = async (alertId: number) => {
    await api.acknowledgeAlert(alertId);
    void loadData(granularity);
  };

  if (loading) return <LoadingState text="Loading SOLAR FARM AI command center..." />;
  if (error || !summary) return <ErrorState message={error || 'No dashboard data'} onRetry={() => void loadData()} />;

  const { kpis, weather, zones, alerts, latest_readings } = summary;

  return (
    <div className="space-y-6">
      {/* Top Hero Weather & Microclimate Strip */}
      <div className="glass-dark rounded-2xl p-5 text-white flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-400/20 px-2.5 py-0.5 text-xs font-semibold text-emerald-200">
              <CloudSun className="h-3.5 w-3.5 text-amber-300" />
              {weather.condition}
            </span>
            <span className="rounded-full bg-amber-400/20 px-2 py-0.5 text-[10px] font-semibold text-amber-200">
              SIMULATED MICROCLIMATE
            </span>
          </div>
          <h2 className="text-xl font-bold tracking-tight">
            {summary.project_name} — Autonomous Agrivoltaic Operations
          </h2>
          <p className="text-xs text-emerald-100/80">
            Real-time simulated telemetry across {zones.length} agrivoltaic zones ({kpis.total_farm_area_ha} ha total).
          </p>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-emerald-200/80 flex items-center gap-1"><Sun className="h-3.5 w-3.5 text-amber-300" /> Irradiance</div>
            <div className="mt-1 text-base font-bold">{weather.irradiance_wm2} W/m²</div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-emerald-200/80 flex items-center gap-1"><Thermometer className="h-3.5 w-3.5 text-emerald-300" /> Ambient</div>
            <div className="mt-1 text-base font-bold">{weather.temp_c}°C</div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-emerald-200/80 flex items-center gap-1"><Droplets className="h-3.5 w-3.5 text-sky-300" /> Humidity</div>
            <div className="mt-1 text-base font-bold">{weather.humidity_pct}%</div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-emerald-200/80 flex items-center gap-1"><Wind className="h-3.5 w-3.5 text-emerald-200" /> Wind / UV</div>
            <div className="mt-1 text-base font-bold">{weather.wind_kmh} km/h · UV {weather.uv_index}</div>
          </div>
        </div>
      </div>

      {/* 10 Core KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <StatCard
          title="Total Farm Area"
          value={`${kpis.total_farm_area_ha} ha`}
          subtitle={`${zones.length} Dual-Use Zones`}
          icon={<MapPin className="h-5 w-5" />}
          accent="green"
          simulated={false}
        />
        <StatCard
          title="Active Robots"
          value={`${kpis.active_robots} / ${kpis.total_robots}`}
          subtitle="Solar Fleet Operational"
          icon={<Bot className="h-5 w-5" />}
          accent="emerald"
        />
        <StatCard
          title="Solar Power"
          value={`${kpis.solar_power_kw} kW`}
          subtitle={`${kpis.solar_daily_kwh} kWh today`}
          icon={<Sun className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Battery Storage"
          value={`${kpis.battery_soc_pct}%`}
          subtitle={kpis.battery_status}
          icon={<BatteryCharging className="h-5 w-5" />}
          accent="green"
        />
        <StatCard
          title="Avg Soil Moisture"
          value={`${kpis.soil_moisture_pct}%`}
          subtitle={kpis.irrigation_status}
          icon={<Droplets className="h-5 w-5" />}
          accent="sky"
        />
        <StatCard
          title="Temperature"
          value={`${kpis.ambient_temp_c}°C`}
          subtitle="Under-panel moderated"
          icon={<Thermometer className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Air Humidity"
          value={`${kpis.humidity_pct}%`}
          subtitle="Canopy microclimate"
          icon={<Gauge className="h-5 w-5" />}
          accent="sky"
        />
        <StatCard
          title="Water Consumed"
          value={`${kpis.water_consumption_liters.toLocaleString()} L`}
          subtitle="Smart drip savings active"
          icon={<Waves className="h-5 w-5" />}
          accent="sky"
        />
        <StatCard
          title="Crop Health"
          value={`${kpis.crop_health_score}%`}
          subtitle={kpis.crop_health_label}
          icon={<Leaf className="h-5 w-5" />}
          accent="green"
        />
        <StatCard
          title="Irrigation Status"
          value={kpis.irrigation_status.split(' ')[0]}
          subtitle={kpis.irrigation_status}
          icon={<Activity className="h-5 w-5" />}
          accent="emerald"
        />
      </div>

      {/* Analytics Granularity Bar + 4 Graphs */}
      <div className="glass-card rounded-2xl p-5 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-emerald-950">Farm Performance Analytics</h3>
            <p className="text-xs text-slate-500">
              Solar generation, soil moisture retention, smart water usage & autonomous robot productivity
            </p>
          </div>
          <div className="flex items-center gap-2">
            <SimulatedBadge label="Simulated Historical Series" />
            <div className="inline-flex rounded-xl bg-emerald-950/5 p-1 border border-emerald-900/10">
              {(['daily', 'weekly', 'monthly'] as const).map((g) => (
                <button
                  key={g}
                  onClick={() => setGranularity(g)}
                  className={`rounded-lg px-3 py-1 text-xs font-semibold capitalize transition cursor-pointer ${
                    granularity === g
                      ? 'bg-emerald-800 text-white shadow-sm'
                      : 'text-slate-600 hover:text-emerald-900'
                  }`}
                >
                  {g}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {/* Solar Generation Graph */}
          <div className="rounded-xl border border-emerald-900/10 bg-white/70 p-4">
            <h4 className="text-xs font-bold uppercase tracking-wide text-emerald-900 mb-3">
              Solar Generation (kWh)
            </h4>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={analytics}>
                  <defs>
                    <linearGradient id="solarGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#F59E0B" stopOpacity={0.45} />
                      <stop offset="95%" stopColor="#F59E0B" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="period_label" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Area type="monotone" dataKey="solar_generated_kwh" name="Solar kWh" stroke="#D97706" fill="url(#solarGrad)" strokeWidth={2.5} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Soil Moisture Graph */}
          <div className="rounded-xl border border-emerald-900/10 bg-white/70 p-4">
            <h4 className="text-xs font-bold uppercase tracking-wide text-emerald-900 mb-3">
              Soil Moisture Trend (%)
            </h4>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={analytics}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="period_label" tick={{ fontSize: 11 }} />
                  <YAxis domain={[25, 65]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="soil_moisture_avg_pct" name="Moisture %" stroke="#16A34A" strokeWidth={2.5} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Water Usage Graph */}
          <div className="rounded-xl border border-emerald-900/10 bg-white/70 p-4">
            <h4 className="text-xs font-bold uppercase tracking-wide text-emerald-900 mb-3">
              Irrigation Water Usage (Liters)
            </h4>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="period_label" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="water_used_liters" name="Water (L)" fill="#0284C7" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Robot Activity Graph */}
          <div className="rounded-xl border border-emerald-900/10 bg-white/70 p-4">
            <h4 className="text-xs font-bold uppercase tracking-wide text-emerald-900 mb-3">
              Autonomous Robot Tasks Completed
            </h4>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="period_label" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="robot_tasks_completed" name="Tasks Completed" fill="#15803D" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>

      {/* Live Zone Readings + AI Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-card rounded-2xl p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-emerald-950">Live Zone Telemetry Feed</h3>
              <p className="text-xs text-slate-500">Latest readings from ESP32-compatible sensor nodes</p>
            </div>
            <SimulatedBadge label="Simulated Live Feed" />
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-emerald-900/10 text-slate-500">
                  <th className="pb-2.5 font-semibold">Zone / Crop</th>
                  <th className="pb-2.5 font-semibold">Node</th>
                  <th className="pb-2.5 font-semibold">Moisture</th>
                  <th className="pb-2.5 font-semibold">Temp</th>
                  <th className="pb-2.5 font-semibold">pH</th>
                  <th className="pb-2.5 font-semibold">Irradiance</th>
                  <th className="pb-2.5 font-semibold">Irrigation</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-emerald-900/5">
                {zones.map((z) => {
                  const reading = latest_readings.find((r) => r.zone_id === z.id);
                  return (
                    <tr key={z.id} className="hover:bg-emerald-50/40">
                      <td className="py-3">
                        <div className="font-semibold text-slate-900">{z.code} · {z.crop_type}</div>
                        <div className="text-[11px] text-slate-500">{z.name}</div>
                      </td>
                      <td className="py-3 font-mono text-[11px] text-slate-600">{reading?.node_id ?? '—'}</td>
                      <td className="py-3 font-semibold text-emerald-800">{reading?.soil_moisture_pct ?? '—'}%</td>
                      <td className="py-3">{reading?.ambient_temp_c ?? '—'}°C</td>
                      <td className="py-3">{reading?.soil_ph ?? '—'}</td>
                      <td className="py-3">{reading?.solar_irradiance_wm2 ?? '—'} W/m²</td>
                      <td className="py-3">
                        <span
                          className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                            z.irrigation_active
                              ? 'bg-sky-100 text-sky-800'
                              : 'bg-slate-100 text-slate-600'
                          }`}
                        >
                          {z.irrigation_active ? 'Active Drip' : 'Standby'}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* AI Farm Alerts */}
        <div className="glass-card rounded-2xl p-5 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-emerald-950">AI Farm Alerts</h3>
            <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
              {alerts.filter((a) => !a.acknowledged).length} Active
            </span>
          </div>
          <div className="space-y-3 flex-1 overflow-y-auto max-h-80 pr-1">
            {alerts.map((alert) => (
              <div
                key={alert.id}
                className={`rounded-xl border p-3 text-xs transition ${
                  alert.acknowledged
                    ? 'border-slate-200 bg-slate-50/70 opacity-70'
                    : alert.severity === 'critical'
                      ? 'border-red-200 bg-red-50/80'
                      : alert.severity === 'warning'
                        ? 'border-amber-200 bg-amber-50/80'
                        : 'border-emerald-200 bg-emerald-50/70'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <span className="font-bold text-slate-900">{alert.title}</span>
                  {!alert.acknowledged && (
                    <button
                      onClick={() => void handleAckAlert(alert.id)}
                      className="text-[11px] font-semibold text-emerald-800 hover:underline shrink-0 cursor-pointer"
                    >
                      Ack
                    </button>
                  )}
                </div>
                <p className="mt-1 text-slate-600 leading-relaxed">{alert.message}</p>
                <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                  <span>{alert.source}</span>
                  {alert.acknowledged && (
                    <span className="inline-flex items-center gap-1 text-emerald-700 font-medium">
                      <CheckCircle2 className="h-3 w-3" /> Resolved
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
