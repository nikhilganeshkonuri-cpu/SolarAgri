import { useEffect, useState } from 'react';
import {
  BatteryCharging,
  Bot,
  Droplets,
  Sliders,
  Sprout,
  Sun,
  Zap,
} from 'lucide-react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import type { AgrivoltaicsOverview, FarmZone, SolarArray } from '../types/farm';
import { ErrorState, LoadingState, SimulatedBadge, StatCard } from '../components/SharedUI';

export function AgrivoltaicsView({ refreshTrigger }: { refreshTrigger: number }) {
  const [data, setData] = useState<AgrivoltaicsOverview | null>(null);
  const [selectedZoneId, setSelectedZoneId] = useState<number>(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [savingId, setSavingId] = useState<number | null>(null);

  const loadData = async () => {
    try {
      setError(null);
      const res = await api.getAgrivoltaicsOverview();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load agrivoltaics overview');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, [refreshTrigger]);

  const handleTiltChange = async (arr: SolarArray, newTilt: number) => {
    setSavingId(arr.id);
    try {
      await api.updateSolarTilt(arr.id, newTilt, arr.shade_mode);
      await loadData();
    } finally {
      setSavingId(null);
    }
  };

  const handleToggleIrrigation = async (zone: FarmZone) => {
    setSavingId(zone.id);
    try {
      await api.toggleZoneIrrigation(zone.id, !zone.irrigation_active);
      await loadData();
    } finally {
      setSavingId(null);
    }
  };

  if (loading) return <LoadingState text="Loading agrivoltaic solar arrays & microgrid..." />;
  if (error || !data) return <ErrorState message={error || 'No agrivoltaic data'} onRetry={() => void loadData()} />;

  const { summary, battery, arrays, zones, synergy_series } = data;
  const selectedZone = zones.find((z) => z.id === selectedZoneId) ?? zones[0];
  const selectedArray = arrays.find((a) => a.zone_id === selectedZone?.id) ?? arrays[0];

  return (
    <div className="space-y-6">
      {/* Top Energy KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Solar Generation"
          value={`${summary.current_generation_kw} kW`}
          subtitle={`${summary.daily_energy_kwh} kWh today · ${summary.monthly_energy_kwh.toLocaleString()} kWh/mo`}
          icon={<Sun className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Battery Vault SoC"
          value={`${battery?.soc_pct ?? 0}%`}
          subtitle={`${battery?.capacity_kwh ?? 0} kWh · ${battery?.autonomy_hours ?? 0}h autonomy`}
          icon={<BatteryCharging className="h-5 w-5" />}
          accent="green"
        />
        <StatCard
          title="Equipment & Pumps"
          value={`${summary.equipment_consumption_kw} kW`}
          subtitle={`Irrigation pumps: ${summary.irrigation_pump_kw} kW`}
          icon={<Droplets className="h-5 w-5" />}
          accent="sky"
        />
        <StatCard
          title="Available for Robotics"
          value={`${summary.available_for_robotics_kw} kW`}
          subtitle={`Surplus clean power · LER ${summary.land_equivalent_ratio}x`}
          icon={<Bot className="h-5 w-5" />}
          accent="emerald"
        />
      </div>

      {/* Interactive Agrivoltaic Farm Layout */}
      <div className="glass-card rounded-2xl p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-emerald-950">
              Interactive Agrivoltaic Farm Layout & Energy Distribution
            </h3>
            <p className="text-xs text-slate-500">
              Click any zone block to inspect elevated solar panels, crop canopy shading, irrigation pipelines, battery storage & robots
            </p>
          </div>
          <SimulatedBadge label="Interactive Simulated Twin" />
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-5 items-start">
          {/* Interactive Spatial SVG Map */}
          <div className="xl:col-span-2 rounded-2xl border border-emerald-900/15 bg-gradient-to-br from-emerald-950 via-emerald-900 to-[#0C4429] p-4 text-white">
            <svg viewBox="0 0 760 400" className="w-full h-auto rounded-xl">
              {/* Background field grid */}
              <rect x="0" y="0" width="760" height="400" rx="14" fill="#0A2E1D" />
              <line x1="380" y1="20" x2="380" y2="380" stroke="#1E5F3F" strokeDasharray="4 4" />
              <line x1="20" y1="200" x2="740" y2="200" stroke="#1E5F3F" strokeDasharray="4 4" />

              {/* Central Battery & Microgrid Hub */}
              <g transform="translate(325, 162)">
                <rect width="110" height="76" rx="10" fill="#134E31" stroke="#34D399" strokeWidth="2" />
                <text x="55" y="24" textAnchor="middle" fill="#A7F3D0" fontSize="10" fontWeight="bold">
                  BATTERY VAULT
                </text>
                <text x="55" y="45" textAnchor="middle" fill="#FFFFFF" fontSize="16" fontWeight="bold">
                  {battery?.soc_pct ?? 84}% SoC
                </text>
                <text x="55" y="62" textAnchor="middle" fill="#FCD34D" fontSize="10">
                  +{summary.current_generation_kw} kW Solar
                </text>
              </g>

              {/* Animated Solar Energy Distribution Lines */}
              <path d="M 180 95 L 325 188" stroke="#FBBF24" strokeWidth="2.5" className="animate-solar-flow" fill="none" />
              <path d="M 580 95 L 435 188" stroke="#FBBF24" strokeWidth="2.5" className="animate-solar-flow" fill="none" />
              <path d="M 180 305 L 325 212" stroke="#FBBF24" strokeWidth="2.5" className="animate-solar-flow" fill="none" />
              <path d="M 580 305 L 435 212" stroke="#FBBF24" strokeWidth="2.5" className="animate-solar-flow" fill="none" />

              {/* 4 Agrivoltaic Zones */}
              {zones.map((z, idx) => {
                const coords = [
                  { x: 28, y: 24 },
                  { x: 422, y: 24 },
                  { x: 28, y: 222 },
                  { x: 422, y: 222 },
                ][idx] ?? { x: 28, y: 24 };
                const arr = arrays.find((a) => a.zone_id === z.id);
                const isSelected = selectedZone?.id === z.id;

                return (
                  <g
                    key={z.id}
                    transform={`translate(${coords.x}, ${coords.y})`}
                    onClick={() => setSelectedZoneId(z.id)}
                    className="cursor-pointer"
                  >
                    <rect
                      width="310"
                      height="154"
                      rx="12"
                      fill={isSelected ? '#165336' : '#103D27'}
                      stroke={isSelected ? '#FBBF24' : '#2A7A53'}
                      strokeWidth={isSelected ? 2.5 : 1.5}
                    />
                    {/* Crop rows underneath */}
                    {[0, 1, 2].map((row) => (
                      <rect
                        key={row}
                        x="18"
                        y={52 + row * 28}
                        width="274"
                        height="12"
                        rx="6"
                        fill="#15803D"
                        opacity="0.85"
                      />
                    ))}
                    {/* Elevated Solar Panels */}
                    {[0, 1, 2].map((panel) => (
                      <rect
                        key={panel}
                        x={24 + panel * 92}
                        y="38"
                        width="76"
                        height="34"
                        rx="4"
                        fill="#1E3A8A"
                        stroke="#60A5FA"
                        strokeWidth="1.2"
                        opacity="0.9"
                      />
                    ))}
                    {/* Irrigation Pipeline */}
                    <line
                      x1="16"
                      y1="138"
                      x2="294"
                      y2="138"
                      stroke={z.irrigation_active ? '#38BDF8' : '#475569'}
                      strokeWidth="3"
                      strokeDasharray={z.irrigation_active ? '8 4' : undefined}
                    />
                    {/* Solar Robot Icon Dot */}
                    <circle cx={265 - idx * 30} cy="108" r="10" fill="#F59E0B" stroke="#FFF" strokeWidth="1.5" />
                    <text x={265 - idx * 30} y="112" textAnchor="middle" fill="#0F172A" fontSize="9" fontWeight="bold">
                      R{idx + 1}
                    </text>

                    {/* Labels */}
                    <text x="16" y="23" fill="#ECFDF5" fontSize="12" fontWeight="bold">
                      {z.code}: {z.crop_type} ({z.area_hectares} ha)
                    </text>
                    <text x="294" y="23" textAnchor="end" fill="#FDE68A" fontSize="11" fontWeight="bold">
                      {arr?.current_power_kw ?? 0} kW · {z.shade_ratio_pct}% Shade
                    </text>
                    <text x="16" y="128" fill="#BAE6FD" fontSize="10">
                      {z.irrigation_active ? 'Irrigation Pipeline: FLOWING' : 'Irrigation Pipeline: Standby'}
                    </text>
                  </g>
                );
              })}
            </svg>

            <div className="mt-3 flex flex-wrap items-center gap-4 text-[11px] text-emerald-100/90">
              <span className="inline-flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded bg-blue-700 border border-blue-400" /> Elevated Bifacial Panels</span>
              <span className="inline-flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded bg-green-600" /> Under-Canopy Crops</span>
              <span className="inline-flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-amber-400" /> Solar Farm Robots</span>
              <span className="inline-flex items-center gap-1.5"><span className="h-1 w-4 bg-sky-400" /> Solar Drip Pipelines</span>
            </div>
          </div>

          {/* Selected Zone Inspector & Controls */}
          {selectedZone && selectedArray && (
            <div className="rounded-2xl border border-emerald-900/15 bg-white p-4 space-y-4">
              <div className="flex items-start justify-between">
                <div>
                  <span className="text-[11px] font-bold uppercase text-emerald-700">{selectedZone.code}</span>
                  <h4 className="text-base font-bold text-slate-900">{selectedZone.name}</h4>
                  <p className="text-xs text-slate-500">{selectedArray.name}</p>
                </div>
                <Sprout className="h-5 w-5 text-emerald-600" />
              </div>

              <div className="grid grid-cols-2 gap-2.5 text-xs">
                <div className="rounded-xl bg-emerald-50 p-2.5">
                  <div className="text-slate-500">Crop & Stage</div>
                  <div className="font-bold text-emerald-950">{selectedZone.crop_type}</div>
                  <div className="text-[11px] text-emerald-700">{selectedZone.growth_stage}</div>
                </div>
                <div className="rounded-xl bg-amber-50 p-2.5">
                  <div className="text-slate-500">Array Output</div>
                  <div className="font-bold text-amber-900">{selectedArray.current_power_kw} / {selectedArray.capacity_kw} kW</div>
                  <div className="text-[11px] text-amber-700">{selectedArray.efficiency_pct}% eff · {selectedArray.panel_temp_c}°C</div>
                </div>
              </div>

              {/* Tilt Angle Slider */}
              <div className="space-y-2 pt-1 border-t border-slate-100">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-slate-700 flex items-center gap-1.5">
                    <Sliders className="h-3.5 w-3.5 text-emerald-700" /> Panel Tilt & Crop Shade
                  </span>
                  <span className="font-bold text-emerald-900">
                    {selectedArray.tilt_angle_deg}° ({selectedZone.shade_ratio_pct}% shade)
                  </span>
                </div>
                <input
                  type="range"
                  min={10}
                  max={55}
                  step={1}
                  value={selectedArray.tilt_angle_deg}
                  disabled={savingId === selectedArray.id}
                  onChange={(e) => void handleTiltChange(selectedArray, Number(e.target.value))}
                  className="w-full accent-emerald-700 cursor-pointer"
                />
                <p className="text-[11px] text-slate-500">
                  Shade reduces soil evaporation by ~{summary.evaporation_reduction_pct}% and cools canopy by ~{summary.canopy_cooling_c}°C.
                </p>
              </div>

              {/* Solar Irrigation Control */}
              <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
                <div className="text-xs">
                  <div className="font-semibold text-slate-800">Solar Drip Pump</div>
                  <div className="text-[11px] text-slate-500">
                    {selectedZone.irrigation_active ? 'Running on solar bus' : 'Standby'}
                  </div>
                </div>
                <button
                  onClick={() => void handleToggleIrrigation(selectedZone)}
                  disabled={savingId === selectedZone.id}
                  className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
                    selectedZone.irrigation_active
                      ? 'bg-sky-600 text-white hover:bg-sky-700'
                      : 'bg-emerald-800 text-white hover:bg-emerald-900'
                  }`}
                >
                  {selectedZone.irrigation_active ? 'Stop Solar Pump' : 'Start Solar Pump'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Solar Arrays Table + Solar vs Crop Productivity Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card rounded-2xl p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-emerald-950">Solar Array Performance</h3>
              <p className="text-xs text-slate-500">Panel output, shade mode & thermal efficiency</p>
            </div>
            <Zap className="h-5 w-5 text-amber-500" />
          </div>
          <div className="space-y-3">
            {arrays.map((arr) => (
              <div key={arr.id} className="rounded-xl border border-emerald-900/10 bg-white/80 p-3.5 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{arr.name}</span>
                  <span className="rounded-full bg-emerald-100 text-emerald-800 px-2 py-0.5 text-[11px] font-semibold">
                    {arr.status}
                  </span>
                </div>
                <div className="mt-2 grid grid-cols-4 gap-2 text-[11px] text-slate-600">
                  <div><span className="text-slate-400 block">Power</span><strong>{arr.current_power_kw} kW</strong></div>
                  <div><span className="text-slate-400 block">Daily</span><strong>{arr.daily_energy_kwh} kWh</strong></div>
                  <div><span className="text-slate-400 block">Tilt</span><strong>{arr.tilt_angle_deg}°</strong></div>
                  <div><span className="text-slate-400 block">Eff.</span><strong>{arr.efficiency_pct}%</strong></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card rounded-2xl p-5">
          <div className="mb-4">
            <h3 className="text-base font-bold text-emerald-950">
              Solar Energy vs. Agricultural Productivity
            </h3>
            <p className="text-xs text-slate-500">
              Dual-use agrivoltaics correlation: monthly solar MWh, crop yield index & water saved (kL)
            </p>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={synergy_series}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Line type="monotone" dataKey="solar_mwh" name="Solar (MWh)" stroke="#F59E0B" strokeWidth={2.5} />
                <Line type="monotone" dataKey="crop_yield_index" name="Crop Yield Index" stroke="#16A34A" strokeWidth={2.5} />
                <Line type="monotone" dataKey="water_saved_kl" name="Water Saved (kL)" stroke="#0284C7" strokeWidth={2.5} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
