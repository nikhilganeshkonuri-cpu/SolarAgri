import type { ReactNode } from 'react';
import { AlertTriangle, Loader2, Radio } from 'lucide-react';

export function SimulatedBadge({ label = 'Simulated Telemetry' }: { label?: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
      <span className="h-1.5 w-1.5 rounded-full bg-amber-500 animate-pulse" />
      {label}
    </span>
  );
}

export function LiveBadge({ label = 'Live Simulation' }: { label?: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800">
      <Radio className="h-3 w-3 text-emerald-600 animate-pulse" />
      {label}
    </span>
  );
}

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: ReactNode;
  accent?: 'green' | 'amber' | 'sky' | 'emerald';
  simulated?: boolean;
}

export function StatCard({
  title,
  value,
  subtitle,
  icon,
  accent = 'green',
  simulated = true,
}: StatCardProps) {
  const accentMap = {
    green: 'bg-emerald-100 text-emerald-800',
    emerald: 'bg-teal-100 text-teal-800',
    amber: 'bg-amber-100 text-amber-800',
    sky: 'bg-sky-100 text-sky-800',
  };

  return (
    <div className="glass-card rounded-2xl p-4 transition-all hover:shadow-md hover:border-emerald-700/25">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{title}</p>
          <p className="mt-1.5 text-2xl font-bold tracking-tight text-slate-900">{value}</p>
        </div>
        <div className={`rounded-xl p-2.5 ${accentMap[accent]}`}>{icon}</div>
      </div>
      <div className="mt-3 flex items-center justify-between gap-2">
        <span className="text-xs text-slate-600 truncate">{subtitle}</span>
        {simulated && (
          <span className="text-[10px] font-medium text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200/80 shrink-0">
            SIM
          </span>
        )}
      </div>
    </div>
  );
}

export function LoadingState({ text = 'Loading farm telemetry...' }: { text?: string }) {
  return (
    <div className="glass-card rounded-2xl p-12 flex flex-col items-center justify-center gap-3 text-emerald-900">
      <Loader2 className="h-8 w-8 animate-spin text-emerald-600" />
      <p className="text-sm font-medium text-slate-600">{text}</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="rounded-2xl border border-red-200 bg-red-50/80 p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
      <div className="flex items-start gap-3">
        <AlertTriangle className="h-5 w-5 text-red-600 mt-0.5 shrink-0" />
        <div>
          <h3 className="text-sm font-semibold text-red-900">Telemetry Connection Issue</h3>
          <p className="text-xs text-red-700 mt-1">{message}</p>
        </div>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="rounded-xl bg-red-600 px-4 py-2 text-xs font-semibold text-white hover:bg-red-700 transition cursor-pointer"
        >
          Retry Sync
        </button>
      )}
    </div>
  );
}
