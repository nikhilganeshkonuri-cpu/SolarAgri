import { useState, type ReactNode } from 'react';
import {
  BarChart3,
  Bot,
  Cpu,
  LayoutDashboard,
  Menu,
  RefreshCw,
  Sparkles,
  Sprout,
  Sun,
  X,
} from 'lucide-react';
import { LiveBadge, SimulatedBadge } from './SharedUI';

export type NavTab =
  | 'dashboard'
  | 'agrivoltaics'
  | 'robots'
  | 'advisory'
  | 'sensors'
  | 'reports';

interface LayoutProps {
  activeTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  onRefresh: () => void;
  lastUpdated: string;
  children: ReactNode;
}

const NAV_ITEMS: { id: NavTab; label: string; desc: string; icon: ReactNode }[] = [
  { id: 'dashboard', label: 'Main Dashboard', desc: 'Farm KPIs & live telemetry', icon: <LayoutDashboard className="h-4 w-4" /> },
  { id: 'agrivoltaics', label: 'Agrivoltaics', desc: 'Solar panels, battery & shade', icon: <Sun className="h-4 w-4" /> },
  { id: 'robots', label: 'Farm Robots', desc: 'Seeding, weeding & scouting', icon: <Bot className="h-4 w-4" /> },
  { id: 'advisory', label: 'AgriSmart AI', desc: 'Crop advisory & chatbot', icon: <Sparkles className="h-4 w-4" /> },
  { id: 'sensors', label: 'IoT Sensors', desc: 'ESP32 nodes & MQTT bus', icon: <Cpu className="h-4 w-4" /> },
  { id: 'reports', label: 'Analytics & Reports', desc: 'Savings & CSV exports', icon: <BarChart3 className="h-4 w-4" /> },
];

export function Layout({
  activeTab,
  onSelectTab,
  onRefresh,
  lastUpdated,
  children,
}: LayoutProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const sidebarBody = (
    <div className="flex h-full flex-col justify-between p-5 text-white">
      <div>
        <div className="flex items-center gap-3 pb-6 border-b border-white/15">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-400 to-amber-400 text-emerald-950 shadow-lg">
            <Sprout className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-base font-bold tracking-wide text-white">SOLAR FARM AI</h1>
            <p className="text-[10px] text-emerald-200/90 leading-tight">
              Smart Farming. Clean Energy.
            </p>
          </div>
        </div>

        <nav className="mt-6 space-y-1.5">
          {NAV_ITEMS.map((item) => {
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => {
                  onSelectTab(item.id);
                  setMobileOpen(false);
                }}
                className={`w-full flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-left transition cursor-pointer ${
                  active
                    ? 'bg-white text-emerald-950 shadow-md'
                    : 'text-emerald-100/90 hover:bg-white/10 hover:text-white'
                }`}
              >
                <span className={active ? 'text-emerald-700' : 'text-emerald-300'}>{item.icon}</span>
                <div className="min-w-0">
                  <div className="text-sm font-semibold leading-tight">{item.label}</div>
                  <div className={`text-[11px] truncate ${active ? 'text-emerald-700/80' : 'text-emerald-200/70'}`}>
                    {item.desc}
                  </div>
                </div>
              </button>
            );
          })}
        </nav>
      </div>

      <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 text-xs space-y-2">
        <div className="flex items-center justify-between">
          <span className="font-semibold text-emerald-100">System Mode</span>
          <span className="h-2 w-2 rounded-full bg-amber-400 animate-pulse" />
        </div>
        <p className="text-[11px] text-emerald-100/80 leading-relaxed">
          Running realistic sensor, solar & robotics simulation. Ready for ESP32 MQTT bridge.
        </p>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex flex-col lg:flex-row">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block lg:w-68 lg:shrink-0 glass-dark sticky top-0 h-screen">
        {sidebarBody}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-900/50" onClick={() => setMobileOpen(false)} />
          <div className="relative z-10 w-72 glass-dark h-full">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute right-3 top-4 rounded-lg p-1.5 text-white/80 hover:bg-white/10"
              aria-label="Close navigation"
            >
              <X className="h-5 w-5" />
            </button>
            {sidebarBody}
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-30 border-b border-emerald-900/10 bg-white/80 backdrop-blur-md px-4 sm:px-6 py-3">
          <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setMobileOpen(true)}
                className="lg:hidden rounded-xl border border-emerald-900/15 p-2 text-emerald-900 hover:bg-emerald-50"
                aria-label="Open navigation"
              >
                <Menu className="h-5 w-5" />
              </button>
              <div>
                <h2 className="text-sm sm:text-base font-bold text-emerald-950">
                  {NAV_ITEMS.find((i) => i.id === activeTab)?.label}
                </h2>
                <p className="text-[11px] text-slate-500 hidden sm:block">
                  Smart Farming. Clean Energy. Intelligent Automation.
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2 sm:gap-3">
              <LiveBadge />
              <SimulatedBadge label="Simulated Hardware" />
              <span className="hidden md:inline text-[11px] text-slate-500">
                Synced {lastUpdated}
              </span>
              <button
                onClick={onRefresh}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-900 transition cursor-pointer"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                Refresh
              </button>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto space-y-6">
          {children}
        </main>
      </div>
    </div>
  );
}
