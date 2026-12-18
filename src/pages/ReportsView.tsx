import { useEffect, useState } from 'react';
import { Download, Leaf, Sun, TrendingUp, Waves } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import { ErrorState, LoadingState, SimulatedBadge, StatCard } from '../components/SharedUI';

export function ReportsView() {
  const [report, setReport] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getExportReportJson()
      .then(setReport)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load analytics report'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState text="Generating sustainability & yield analytics..." />;
  if (error || !report) return <ErrorState message={error || 'No report data'} />;

  const monthly = (report.monthly_records as Record<string, unknown>[]) ?? [];

  return (
    <div className="space-y-6">
      <div className="glass-card rounded-2xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h3 className="text-base font-bold text-emerald-950">Farmer Analytics & Sustainability Reports</h3>
            <SimulatedBadge label="Simulated Projections" />
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Water conservation, solar energy offset, robotic automation throughput & yield trends
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <a
            href="/api/v1/sensors/reports/export?format=csv"
            download="solar_farm_ai_report.csv"
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-800 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-900"
          >
            <Download className="h-4 w-4" /> Download CSV Report
          </a>
          <a
            href="/api/v1/sensors/reports/export?format=json"
            download="solar_farm_ai_report.json"
            className="inline-flex items-center gap-2 rounded-xl border border-emerald-800/20 bg-white px-4 py-2 text-xs font-semibold text-emerald-900 hover:bg-emerald-50"
          >
            <Download className="h-4 w-4" /> Export JSON
          </a>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Water Saved (Est.)"
          value={`${String(report.estimated_water_saved_pct)}%`}
          subtitle="Agrivoltaic shade + smart drip"
          icon={<Waves className="h-5 w-5" />}
          accent="sky"
        />
        <StatCard
          title="CO₂ Offset (Est.)"
          value={`${Number(report.estimated_diesel_co2_offset_kg).toLocaleString()} kg`}
          subtitle="Solar vs. diesel pumps & tractors"
          icon={<Leaf className="h-5 w-5" />}
          accent="green"
        />
        <StatCard
          title="Monthly Solar Yield"
          value={`${Number(report.monthly_solar_kwh).toLocaleString()} kWh`}
          subtitle={`${String(report.solar_capacity_kw)} kWp installed`}
          icon={<Sun className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Active Farm Robots"
          value={String(report.active_robots)}
          subtitle={`${String(report.farm_area_ha)} ha covered`}
          icon={<TrendingUp className="h-5 w-5" />}
          accent="emerald"
        />
      </div>

      <div className="glass-card rounded-2xl p-5">
        <h4 className="text-sm font-bold text-emerald-950 mb-4">
          6-Month Solar Generation vs. Robotic Operations
        </h4>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="period" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              <Bar dataKey="solar_generated_kwh" name="Solar Generated (kWh)" fill="#F59E0B" radius={[6, 6, 0, 0]} />
              <Bar dataKey="robot_tasks_completed" name="Robot Tasks Completed" fill="#15803D" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
